#!/usr/bin/env python3
"""
剪贴板历史记录工具 - Clipboard History
记录剪贴板历史，支持快速粘贴和内容搜索。
"""

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

# 数据存储路径
DATA_FILE = Path.home() / '.clipboard_history.json'
MAX_HISTORY = 100


def load_history() -> list:
    """加载剪贴板历史"""
    if DATA_FILE.exists():
        with open(DATA_FILE, 'r') as f:
            return json.load(f)
    return []


def save_history(history: list):
    """保存剪贴板历史"""
    # 限制历史记录数量
    if len(history) > MAX_HISTORY:
        history = history[-MAX_HISTORY:]
    with open(DATA_FILE, 'w') as f:
        json.dump(history, f, indent=2)


def add_to_history(content: str):
    """添加内容到历史记录"""
    history = load_history()
    
    # 检查是否已存在相同内容
    for item in history:
        if item['content'] == content:
            # 更新时间
            item['timestamp'] = datetime.now().isoformat()
            save_history(history)
            return
    
    # 添加新记录
    history.append({
        'content': content,
        'timestamp': datetime.now().isoformat(),
        'type': detect_content_type(content),
    })
    save_history(history)
    print(f"✅ 已添加到历史记录")


def detect_content_type(content: str) -> str:
    """检测内容类型"""
    if content.startswith(('http://', 'https://')):
        return 'url'
    if content.isdigit():
        return 'number'
    if len(content) > 200:
        return 'text_long'
    return 'text'


def list_history(limit: int = 10, search: str = None):
    """显示历史记录"""
    history = load_history()
    
    if search:
        history = [h for h in history if search.lower() in h['content'].lower()]
    
    if not history:
        print("📭 暂无历史记录")
        return
    
    print(f"\n📋 剪贴板历史 ({len(history)} 条记录):\n")
    
    for i, item in enumerate(history[-limit:], 1):
        timestamp = datetime.fromisoformat(item['timestamp']).strftime('%H:%M:%S')
        content_preview = item['content'][:50] + '...' if len(item['content']) > 50 else item['content']
        type_icon = {'url': '🔗', 'number': '🔢', 'text_long': '📝', 'text': '📄'}.get(item['type'], '📄')
        
        print(f"{i}. [{timestamp}] {type_icon} {content_preview}")


def get_content(index: int):
    """获取指定索引的内容"""
    history = load_history()
    
    if index < 1 or index > len(history):
        print(f"❌ 索引无效: {index}")
        return
    
    content = history[-index]['content']
    print(f"\n📋 内容:\n{content}")
    print("\n提示: 使用 'copy' 命令复制到剪贴板")


def copy_to_clipboard(index: int):
    """复制内容到剪贴板"""
    history = load_history()
    
    if index < 1 or index > len(history):
        print(f"❌ 索引无效: {index}")
        return
    
    content = history[-index]['content']
    
    # 尝试复制到剪贴板
    try:
        # Windows
        import subprocess
        subprocess.run(['clip'], input=content.encode('utf-8'), check=True, shell=True)
        print(f"✅ 已复制第 {index} 条内容到剪贴板")
    except Exception:
        print(f"📋 内容:\n{content}")
        print("⚠️ 无法自动复制，请手动复制")


def clear_history():
    """清除历史记录"""
    if DATA_FILE.exists():
        DATA_FILE.unlink()
    print("🗑️ 已清除所有历史记录")


def export_history(output_file: str):
    """导出历史记录"""
    history = load_history()
    with open(output_file, 'w') as f:
        json.dump(history, f, indent=2)
    print(f"📤 已导出到: {output_file}")


def watch_clipboard():
    """监听剪贴板变化"""
    print("👀 开始监听剪贴板... (按 Ctrl+C 停止)")
    
    last_content = None
    try:
        while True:
            try:
                # Windows
                import subprocess
                result = subprocess.run(
                    ['powershell', '-command', 'Get-Clipboard'],
                    capture_output=True, text=True, shell=True
                )
                content = result.stdout.strip()
                
                if content and content != last_content:
                    add_to_history(content)
                    last_content = content
                    
            except Exception as e:
                print(f"⚠️ 错误: {e}")
            
            import time
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("\n👋 已停止监听")


def main():
    parser = argparse.ArgumentParser(
        description='剪贴板历史记录工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
示例:
  %(prog)s add "文本内容"       # 添加内容
  %(prog)s list                 # 显示最近10条
  %(prog)s list --limit 20      # 显示最近20条
  %(prog)s list --search "关键词" # 搜索历史
  %(prog)s get 1                # 获取第1条内容
  %(prog)s copy 1               # 复制第1条到剪贴板
  %(prog)s clear                # 清除历史
  %(prog)s export backup.json   # 导出历史
  %(prog)s watch                # 监听剪贴板
        '''
    )
    
    subparsers = parser.add_subparsers(dest='command', help='子命令')
    
    # add
    add_parser = subparsers.add_parser('add', help='添加内容')
    add_parser.add_argument('content', help='要添加的内容')
    
    # list
    list_parser = subparsers.add_parser('list', help='显示历史')
    list_parser.add_argument('--limit', type=int, default=10, help='显示数量')
    list_parser.add_argument('--search', help='搜索关键词')
    
    # get
    get_parser = subparsers.add_parser('get', help='获取内容')
    get_parser.add_argument('index', type=int, help='索引位置')
    
    # copy
    copy_parser = subparsers.add_parser('copy', help='复制到剪贴板')
    copy_parser.add_argument('index', type=int, help='索引位置')
    
    # clear
    subparsers.add_parser('clear', help='清除历史')
    
    # export
    export_parser = subparsers.add_parser('export', help='导出历史')
    export_parser.add_argument('output', help='输出文件')
    
    # watch
    subparsers.add_parser('watch', help='监听剪贴板')
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    try:
        if args.command == 'add':
            add_to_history(args.content)
        elif args.command == 'list':
            list_history(args.limit, args.search)
        elif args.command == 'get':
            get_content(args.index)
        elif args.command == 'copy':
            copy_to_clipboard(args.index)
        elif args.command == 'clear':
            clear_history()
        elif args.command == 'export':
            export_history(args.output)
        elif args.command == 'watch':
            watch_clipboard()
    except Exception as e:
        print(f"❌ 错误: {e}")


if __name__ == '__main__':
    main()