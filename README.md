# Codex 交付与维护

在 Mac 本地工作，筛选交付件后复制到个人 Google Drive。仓库只版本管理工具与测试。个人资料、账号配置和归档文件留在仓库外。

## 新 Mac 设置

1. 登录桌面版 Google Drive，使用在线访问。在「我的云端硬盘 / Codex」下确认「04 交付成品」「90 已结项归档」均为自己的未共享文件夹。
2. 将仓库检出到 ~/Documents/Codex/codex-toolkit。将 Google 账号邮箱单独写入 ~/Documents/Codex/.archive-account 一行，仅本机使用。脚本按 macOS 中文目录定位，挂载路径不同会停止。
3. 在工具目录执行 `python3 -m unittest -v`。新设备需单独配置 Codex 偏好及定期任务。

## 保存交付件

先人工或由 Codex 逐项核对文件内容和公开范围。仅处理普通最终成果，不批量上传目录。个人资料、登录截图、聊天、诊断记录和密钥不上传。内置文件名及常见凭据检查仅为辅助，不能识别图片和所有文档里的隐私。

```sh
python3 archive.py --project 画册 /完整路径/成品.pdf
python3 archive.py --apply --project 画册 /完整路径/成品.pdf
```

默认先预览。加 --apply 后写入「04 交付成品 / 当天日期 / 项目」。补交时用 --date YYYY-MM-DD 指定原日期。历史成果另加 --history 进入「90 已结项归档」。只有已复核的 ZIP 才能加 --reviewed-zip。相同文件跳过，同名不同内容递增版本。原件始终保留。

SHA-256 只核对本机和同步目录。须在 Drive 服务端查询文件大小和校验值，才能确认远端一致。若复制中断，保留本机文件并检查云端是否存在部分副本。同步会传播删除操作，重要原件另行备份。

## 缓存维护

`python3 maintenance.py` 预览。加 --clean 直接清除超过 14 天的指定缓存，无法从废纸篓恢复。范围限于本地 Codex 日期项目 work 直属的 swift-cache、fontcache 和有对应源码的 __pycache__ 文件。跳过链接和新近写入的缓存目录。不会清理原件、云端文件、普通临时目录或应用数据。

停用定期维护可在 Codex 自动化中暂停对应任务。停用默认双存可移除本机 ~/.codex/AGENTS.md 中的「交付成果双存」段落。
