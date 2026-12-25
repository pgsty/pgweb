# PGSQL.CC 数据库连接约定

本站的数据库名和应用角色名统一为 `pgweb`。连接参数由 `pgweb/settings_local.py` 提供，独立工具通过 `pgweb.dbconfig.connect_pgweb()` 复用同一份 Django 配置。密码只放在各环境的私有配置或 libpq 凭据文件中。

## 连接目标

| 环境 | 入口 | 用途 |
| --- | --- | --- |
| 本地开发 | `psql pgweb` | 本地开发机的 `pgweb` 库 |
| 本地测试 | `psql -h m0 -U pgweb` | m0 上的测试数据副本 |
| 生产数据库，从本地访问 | `psql postgresql://pgweb:@pg.pgsty.com:5436` | 通过 HA 入口访问 `pgweb` 库的当前主库 |
| 生产应用 | `127.0.0.1:5436` | r1 上的本地 HA 入口，使用私有应用密码 |

5436 会自动路由到 primary 的 5432，应用和维护工具都使用 `pgweb` 数据库。生产应用配置模板见 [`tools/deploy/pgsql.cc/settings.py`](../tools/deploy/pgsql.cc/settings.py)。它明确设置本机 5436、`pgweb` 用户和连接超时，不携带密码。

当前公网服务由 r9 的 Nginx 终止 TLS，再反代至 r1 的 `/data/app/pgweb` 和 `pgweb.service`。`ssh pg` 上的 `/data/app/pgsql.cc` 与 `pgsql.cc` 服务保留为回退实例。2026-12-19 已完成本地 `pgweb` 数据库到生产目标的导入、r1 部署和公网切换验收。

r1 使用文件部署，应用目录不含 `.git`。发布应用时把本次提交的完整 40 位哈希写入 `/data/app/pgweb/.release-revision`，与应用文件一起备份和回退。重启 `pgweb` 后核对首页 CSS 和 JS 地址的版本参数与该提交前八位一致。

## Django 与独立工具

- Django、站内全文搜索、手册导入、站点爬虫、百科爬虫和缓存清理钩子均从 `pgweb/settings_local.py` 读取数据库连接。
- `tools/ext/` 的 `--source-db pgext` 仍连接独立的 PGEXT 源库。它的目标库连接仍复用 PGWeb 配置。
- `SITE_SEARCH_ENABLED` 控制站内全文搜索入口。`site_search()` 通过 Django 游标访问当前 `pgweb` 库，不再维护第二个 `SEARCH_DSN`。
- 手册导入和缓存清理工具不再读取各自的 INI 文件。站点爬虫从 `tools/search/crawler/search.ini` 读取非数据库参数，忽略旧的 `db` 字段。

## 测试隔离

测试必须使用独立数据库，不能向业务库运行 Django 测试。测试库名通过 `PGWEB_TEST_DB` 指定，例如：

```bash
PGWEB_DB_HOST=m0 PGWEB_TEST_DB=test_pgweb \
  .venv/bin/python manage.py test pgweb.search pgweb.wiki --noinput --keepdb
```

测试数据库由 `pgweb` 角色预先创建并拥有。运行前确认 `current_database()`、`current_user` 和 `cluster_name`，避免把测试写入 `pgweb` 业务库。

## 发布核验

发布前先在本地和目标库分别执行只读连接核验：

```bash
.venv/bin/python manage.py check
.venv/bin/python manage.py migrate --check
psql -X 'postgresql://pgweb:@pg.pgsty.com:5436' \
  -c "select current_database(), current_user, current_setting('cluster_name'), pg_is_in_recovery()"
```

数据库归档导入目标库后，分别核对迁移记录、核心表行数、序列、全文检索表、百科表和站点页面。恢复过程不使用 `--clean`，不覆盖目标库预置的角色、扩展、权限和监控对象。
