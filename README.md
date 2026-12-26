# IssueLens Study OS — 交互式后端 × AI Agent 知识星图与原理实验室

直连本地 `/home/peng/Desktop/学习规划` 目录的个人学习操作系统：

- **✦ 知识星图 (Spatial Atlas)**：60fps 高清 Canvas 实时渲染 4 篇 · 13 章 · 142+ 真实知识点，支持缩放漫游、筛选、点击飞跃定位、三态点亮爆发粒子动效。
- **◈ 作战驾驶舱 (Mission Control)**：实时读取 `学习进度状态.md`、三道硬死线倒计时、错题与 Bad Case #1 (`2.14.4`) 警报台、60 秒费曼随机抽查卡。
- **❖ 知识点仓库 (Knowledge Vault)**：一键新建、编辑、保存个人费曼笔记与代码片段（持久化在 `storage/user_state.json`，绝不破坏原桌面文件）。
- **⚡ 交互原理实验室 (4 Playable Labs)**：
  1. **Hybrid Search × RRF 实验室**（可一键复现真实 Bad Case #1 `"2.14.4"`）
  2. **PostgreSQL MVCC 并发沙箱**（`xmin/xmax` + ReadView + RC vs RR，直接预习 `3.4.1`）
  3. **FastAPI `asyncio` 事件循环阻塞模拟器**（直观演示 `time.sleep` 卡死协程，提前吃透 W04 `4.2.0`）
  4. **LRU Cache 双向链表 + 哈希演练台**（直接拿下 LC 146）
- **▤ 讲义与图文馆**：实时阅读桌面 19 篇真实 Markdown 讲义与高清原图架构图（支持点击放大灯箱）。
- **⌘ Hot 100 & 面试压测**：12 周算法三态打卡（未刷 / 看解 AC / 48h 盲敲 AC）+ 8 道项目灵魂拷问。

## 启动方式

```bash
cd /home/peng/.gemini/antigravity/scratch/issuelens-study-os
python3 server.py
```

浏览器打开 `http://localhost:8765`。
