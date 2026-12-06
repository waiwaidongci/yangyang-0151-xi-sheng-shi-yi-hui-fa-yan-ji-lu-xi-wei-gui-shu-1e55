# 席声 · 市议会发言记录席位归属

石桥市议会记录室的三人小组收到议程时间戳、第三方控制台流水和书记员席签。党团调位后通道号会复用，手填底稿不能辨认打错的席位，查案结果也容易被后续底稿更新覆盖。席声用归档的已确认元数据排出候选席位，收集两种独立来源的竞争断言，由未参与材料提交的复核员裁定，归档岗按同场全部已裁定的片段生成正式纪要快照。

## 启动

```sh
cp .env.example .env
docker compose up -d --build --wait
docker compose exec -T backend python -m scripts.seed_demo
```

网关在 `http://localhost:18550`，OpenAPI 在 `/openapi.json`，直连后端端口 19550，PostgreSQL 开发端口 18050。五服务包括 Nginx、FastAPI、Python worker、PostgreSQL 和 Redis。开发可在同一 Python 环境安装 `backend/requirements.txt`，按 Compose 配置数据库、Redis 与 JWT 环境变量，在 `backend` 运行 `uvicorn app:app` 及 `python -m worker`。环境示例定义 `GATEWAY_PORT`、`BACKEND_PORT`、`DB_PORT`、`JWT_SECRET`、`DB_PASSWORD`、`COMPOSE_PROJECT_NAME` 和 `SEED_DEMO`。共享部署需自设密码和密钥。

| 角色帐户 | 工作权限 |
|---|---|
| `operator@demo.local` | 编目标定席位、登记转录片段、提复核单和写入证据 |
| `reviewer@demo.local` | 判读证据、个人回避、定案和发布 |
| `viewer@demo.local` | 读取议程和已发布快照 |

三个样例账户初始密码为 `Demo-Repair-2026`，经 `POST /api/auth/login` 登录后携带 Bearer 令牌。可用 `docker compose exec -T backend python -m scripts.create_user --help` 查阅添加独立复核员的办法。

## 演示流程

1. 09:00 读取街巷夜间照明议程 `SQ-2026-1129-A` 的三席席位图。
2. 剪辑稿第 17 段从 749.0 秒到 761.2 秒，原稿写 A-01，控制台元数据为 CH-02。
3. 09:20 为片段启动传统 ML 席位排序，查看整场留出集准确率与训练摘要。
4. 建立复核单，写入 `SQ-LOG-017` 的控制台结论与 `SQ-SHEET-017` 的书记员席签。
5. 缺任一来源时系统阻止定案。来源冲突时复核员选择同案凭证并留下依据。
6. 11:40 签发 `SQ-MINUTES-017`，第 17 段正式记录为 A-02。
7. 14:00 在第二场听证中进行回避演练。此前参与的复核员留下原因，另一位独立复核员可接手。

算法输入仅含模拟布局、控制台通道、区域和议程阶段等分类元数据。用交互项及有符号 512 维特征哈希生成稀疏向量，按完整会议隔离最后两组历史作留出验证，余下样本拟合 L2 多分类逻辑回归，评估后用全部样本重训。输出限定在本场可用的模型已知席位，保留模型原始概率不对过滤后的席位二次归一化。历史不足五场、有效类别不足两席或本场已建模席位不足两席时，计算任务标记失败。排序仅用于候选，不参与自动签发。

`backend/domain` 实现排场、模型、复核与发布，`backend/migrations` 锁定席位关联与发布历史，`backend/foundation` 提供角色、队列、健康、审计及登录限流。角色枚举在 `foundation/auth.py`，证据来源和会场类型在 `domain/schemas.py`，案件状态及证据类型约束在 `120_attribution.sql`。

样例场次和归属材料均为虚构。MIT 许可证。
