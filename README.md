---
title: Ling Desktop
platform: Windows
---

# Ling Desktop

Windows 桌面助手，带有智能避让、换装和 Codex 任务状态面板。手绘风格的角色图由 AI 生成。

## 在新设备上运行

使用带 Tk 的 Windows 版 Python。已在 Python 3.14 下测试。先在源码目录运行以下命令。

```powershell
python -m pip install -r requirements.txt
python ling.pyw
```

鼠标停在角色或信息窗上约 1.35 秒，窗口会淡出，点击可以穿透到下方应用。移开鼠标即可恢复。

在衣柜选择「星眠 · 居家服」，靠近时有机会看到挥手，轻点角色会抱紧抱枕，困了会打哈欠，醒来会伸懒腰。

双击角色可收起或展开面板。滚动滚轮换装，按下滚轮召唤蝴蝶，右键打开设置。

若需要桌面快捷方式及登录自启，在 PowerShell 中运行 `.\install.ps1`。它会更新当前用户的同名快捷方式。每台设备只运行一份助手，切换代码目录前请退出旧版。

## 本地数据和网络

- [任务读取模块](monitor.py) 以只读方式查询本机 Codex 索引和日志，解析相关会话文件。面板可能显示真实任务标题、工作目录名和额度。分享屏幕前可以双击角色收起面板。
- 网络检测在启动时、每五分钟及手动重测时连接 `chatgpt.com:443`，测量 TLS 握手耗时。检测过程不会发送会话内容。
- 个人设置及诊断输出保存在 `%LOCALAPPDATA%\LingDesktop`。跨设备同步源码时请将该目录留在各自电脑上。

## 测试与维护

```powershell
python -m unittest -v
python ling.pyw --preview
python ling.pyw --preview --avoid
```

预览使用空任务列表和默认装扮。它跳过网络检测和桌面截图。单独运行 `check_transparency.py` 会在内存中采样测试窗口区域以检测黑屏。

[提交范围](.gitignore) 只包含列出的文件。新增模块或素材时先检查内容，再更新清单。提交前也请检查本机 Git 的作者名和邮箱。
