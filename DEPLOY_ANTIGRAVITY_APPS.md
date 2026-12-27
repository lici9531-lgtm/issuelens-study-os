# 一键免费上线到 Google Antigravity Apps（`.cloud.run` 永久 HTTPS）

本仓库已全部适配 **Google Cloud Run Starter Tier**（零第三方依赖、监听 `0.0.0.0:${PORT:-8080}`、内置零依赖 Cloud Firestore REST 持久化、已打包桌面学习规划 + Downloads PDF 只读快照 `storage/bundle/`）。

## 第 1 步：把仓库推到你的私有 GitHub 仓库（强烈建议选 Private）
```bash
cd /home/peng/.gemini/antigravity/scratch/issuelens-study-os
git remote add origin https://github.com/<你的用户名>/issuelens-study-os.git
git push -u origin main
```
> 以后桌面有新写的笔记或 Downloads 新增 PDF，只需本机跑一次 `python3 scripts/bundle_for_cloud.py && git add storage/bundle && git commit -m "chore: refresh cloud bundle" && git push`。

## 第 2 步：在 Antigravity 切换到「Remote」会话一键上线
1. 在 Antigravity App 新建对话，将运行环境从 **This Computer** 切换为 **Remote**（或打开 https://antigravity.google.com ），关联刚推送的私有 GitHub 仓库。
2. 粘贴以下提示词发送（首次会弹出卡片让你连接 Google Cloud Starter Tier，用你的 Google AI Pro 个人账号点确认即可）：

```text
请将当前仓库（Python 3.13+ 纯标准库 Web 服务，入口 `python3 server.py`，监听 `0.0.0.0:${PORT:-8080}`）直接部署到 Google Cloud Run（Antigravity Apps Starter Tier），并帮我完成以下配置：
1. 开通并启用当前项目的 Cloud Firestore（`(default)` 数据库），给 Cloud Run 服务账号授予 Firestore 读写权限；
2. 为 Cloud Run 服务设置环境变量：
   - `ISSUELENS_USE_FIRESTORE=1`
   - `ISSUELENS_PASSWORD=<请帮我设置登录密码，例如 mvcc-raft-1224>`
   - `ISSUELENS_TOKEN=<请生成一个 32 位随机 Bearer Token 并告诉我，供我本机 issuelens-sync 技能隔空推送新笔记>`
3. 帮我映射一个好记的自定义 `.cloud.run` 域名（例如 `issuelens-study.cloud.run`，若被占用请推荐可用备选）；
4. 部署完成后帮我实测首页 200、未登录 `/api/bootstrap` 返回 401、登录后 200 并确认进度写入 Firestore 持久化成功。
```

## 第 3 步：让本机每天的反重力聊天继续「一句话隔空更新」云端网站
上线拿到你的 `https://<你的域名>.cloud.run` 和 `ISSUELENS_TOKEN` 后，在本机创建 `~/.config/issuelens/sync.json`（权限 `600`）：
```json
{
  "url": "https://<你的域名>.cloud.run",
  "token": "<上面生成的 ISSUELENS_TOKEN>"
}
```
之后在**任何本机反重力新窗口**聊完知识点，照常说一句：
> 「把刚才聊的知识点用 `issuelens-sync` 存入我的 IssueLens 研习手账」

它就会隔空推送到你的 `.cloud.run` 云端网站并写入 Cloud Firestore，手机/平板打开立刻看到新卡片，**无需重新部署**！
- **需要改网页代码/界面时**：本机改完 `git push`，或在 Antigravity **Remote / Mobile** 会话里直接聊天改完重新部署，原 `.cloud.run` 域名和 Firestore 进度全部保留。
