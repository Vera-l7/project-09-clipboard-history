# 剪贴板历史记录工具 - Clipboard History

一个Python命令行工具，记录剪贴板历史，支持快速粘贴和内容搜索。

## 功能特性

- **历史记录**：记录所有剪贴板内容
- **快速粘贴**：从历史中选择内容粘贴
- **内容搜索**：搜索历史记录中的内容
- **监听模式**：自动监听剪贴板变化
- **导出备份**：导出历史记录为JSON文件

## 使用说明

```bash
# 添加内容
python clipboard_history.py add "文本内容"

# 显示最近10条历史
python clipboard_history.py list

# 显示更多历史
python clipboard_history.py list --limit 20

# 搜索历史
python clipboard_history.py list --search "关键词"

# 获取指定内容
python clipboard_history.py get 1

# 复制到剪贴板
python clipboard_history.py copy 1

# 清除历史
python clipboard_history.py clear

# 导出历史
python clipboard_history.py export backup.json

# 监听剪贴板
python clipboard_history.py watch
```

## 数据存储

- 历史记录保存在: `~/.clipboard_history.json`
- 最大记录数: 100条

## 许可证

MIT License

---

**项目编号**：Project 09  
**作者**：Vera-l7