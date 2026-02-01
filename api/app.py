#!/usr/bin/env python3
"""
规则文件元数据 API
提供规则/模板文件的元数据查询和下载功能
"""

import os
import hashlib
import re
from datetime import datetime, timezone
from pathlib import Path
from flask import Flask, jsonify, request, send_file, abort
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

# 配置目录（容器内路径）
CONFIG_DIR = os.environ.get('CONFIG_DIR', '/app/web/config')
RULES_DIR = os.environ.get('RULES_DIR', '/app/web/rules')

# 允许的文件扩展名（白名单）
ALLOWED_EXTENSIONS = {'.ini', '.conf', '.list', '.yaml', '.yml', '.json', '.txt'}

# 缓存：文件路径 -> (mtime, sha256)
_hash_cache = {}


def is_safe_filename(name: str) -> bool:
    """检查文件名是否安全（防止路径穿越）"""
    if not name:
        return False
    # 禁止路径穿越
    if '..' in name or name.startswith('/') or name.startswith('\\'):
        return False
    # 只允许字母、数字、下划线、连字符、点
    if not re.match(r'^[\w\-\.]+$', name):
        return False
    # 检查扩展名
    ext = Path(name).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        return False
    return True


def get_file_sha256(filepath: str) -> str:
    """计算文件 SHA256，带缓存"""
    try:
        stat = os.stat(filepath)
        mtime = stat.st_mtime
        
        # 检查缓存
        if filepath in _hash_cache:
            cached_mtime, cached_hash = _hash_cache[filepath]
            if cached_mtime == mtime:
                return cached_hash
        
        # 计算新的 hash
        sha256 = hashlib.sha256()
        with open(filepath, 'rb') as f:
            for chunk in iter(lambda: f.read(8192), b''):
                sha256.update(chunk)
        
        result = sha256.hexdigest()
        _hash_cache[filepath] = (mtime, result)
        return result
    except Exception:
        return ''


def get_file_metadata(directory: str, filename: str) -> dict:
    """获取单个文件的元数据"""
    filepath = os.path.join(directory, filename)
    
    if not os.path.isfile(filepath):
        return None
    
    # 防止符号链接逃逸
    real_path = os.path.realpath(filepath)
    real_dir = os.path.realpath(directory)
    if not real_path.startswith(real_dir):
        return None
    
    try:
        stat = os.stat(filepath)
        mtime = datetime.fromtimestamp(stat.st_mtime, tz=timezone.utc)
        
        return {
            'name': filename,
            'size': stat.st_size,
            'mtime': mtime.isoformat(),
            'sha256': get_file_sha256(filepath),
            'dir': directory
        }
    except Exception as e:
        return None


def scan_directory(directory: str) -> list:
    """扫描目录获取所有文件元数据"""
    results = []
    
    if not os.path.isdir(directory):
        return results
    
    try:
        for entry in os.scandir(directory):
            if entry.is_file() and is_safe_filename(entry.name):
                meta = get_file_metadata(directory, entry.name)
                if meta:
                    results.append(meta)
    except PermissionError:
        pass
    
    # 按文件名排序
    results.sort(key=lambda x: x['name'].lower())
    return results


@app.route('/api/config-files', methods=['GET'])
def list_config_files():
    """列出配置/模板文件元数据"""
    try:
        files = scan_directory(CONFIG_DIR)
        return jsonify({
            'success': True,
            'directory': CONFIG_DIR,
            'files': files
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'无法读取配置目录: {str(e)}'
        }), 500


@app.route('/api/rules-files', methods=['GET'])
def list_rules_files():
    """列出规则文件元数据"""
    try:
        files = scan_directory(RULES_DIR)
        return jsonify({
            'success': True,
            'directory': RULES_DIR,
            'files': files
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': f'无法读取规则目录: {str(e)}'
        }), 500


@app.route('/api/config-files/download', methods=['GET'])
def download_config_file():
    """下载配置/模板文件"""
    name = request.args.get('name', '')
    
    # 安全检查
    if not is_safe_filename(name):
        return jsonify({
            'success': False,
            'error': '无效的文件名'
        }), 400
    
    filepath = os.path.join(CONFIG_DIR, name)
    
    # 检查文件是否存在且在白名单目录内
    if not os.path.isfile(filepath):
        return jsonify({
            'success': False,
            'error': '文件不存在'
        }), 404
    
    # 防止符号链接逃逸
    real_path = os.path.realpath(filepath)
    real_dir = os.path.realpath(CONFIG_DIR)
    if not real_path.startswith(real_dir):
        return jsonify({
            'success': False,
            'error': '拒绝访问'
        }), 403
    
    response = send_file(
        filepath,
        as_attachment=True,
        download_name=name,
        mimetype='application/octet-stream'
    )
    response.headers['Cache-Control'] = 'no-store'
    return response


@app.route('/api/rules-files/download', methods=['GET'])
def download_rules_file():
    """下载规则文件"""
    name = request.args.get('name', '')
    
    # 安全检查
    if not is_safe_filename(name):
        return jsonify({
            'success': False,
            'error': '无效的文件名'
        }), 400
    
    filepath = os.path.join(RULES_DIR, name)
    
    if not os.path.isfile(filepath):
        return jsonify({
            'success': False,
            'error': '文件不存在'
        }), 404
    
    # 防止符号链接逃逸
    real_path = os.path.realpath(filepath)
    real_dir = os.path.realpath(RULES_DIR)
    if not real_path.startswith(real_dir):
        return jsonify({
            'success': False,
            'error': '拒绝访问'
        }), 403
    
    response = send_file(
        filepath,
        as_attachment=True,
        download_name=name,
        mimetype='application/octet-stream'
    )
    response.headers['Cache-Control'] = 'no-store'
    return response


@app.route('/api/health', methods=['GET'])
def health_check():
    """健康检查"""
    return jsonify({
        'status': 'ok',
        'config_dir': CONFIG_DIR,
        'rules_dir': RULES_DIR,
        'config_dir_exists': os.path.isdir(CONFIG_DIR),
        'rules_dir_exists': os.path.isdir(RULES_DIR)
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
