# 第三方文档外链

pgsql.cc 通过外链提供第三方手册入口。外站正文不进入本站数据库或搜索索引。

## 首页文档目录

[首页文档区](/#documentation) 按 [PostgreSQL 文档中心](https://doc.pg.center/zh/) 的顺序列出数据库内核、运维工具和扩展，每组 11 项。项目名打开中文文档首页，版本号直达对应手册或发布说明。PostgreSQL 使用本站中文手册。书目由 `data/tutorials.yaml` 单独维护。

在 `pgweb/docs/projects.py` 的 `PROJECT_GROUPS` 维护项目标识、名称、简介、图标、入口和版本。目录含 25 个托管组件和 8 个其他项目。增加或移除版本时，按发布清单同步 `HOSTED_EDITION_COUNT`，当前共 319 版。核对版本时分别检查显示名与实际路径，例如 PgBouncer 的 `v1.26.2` 对应 `v1.26/`，Apache AGE 的 `v1.8.0` 对应 `pg18-v1.8/`。HAProxy 同时列出 LTS 与新系列，pgEdge Spock 并列预发布和稳定版。PGSTY SUITE 分别链接 acdat、pgs3 和 opencc 的手册。

首页直接读取本地目录，筛选由 `media/js/home-projects.js` 在当前页完成。禁用 JavaScript 时仍显示全部项目。

## 三方文档页

顶部和移动端的文档菜单、左侧文档导航与首页文档区都可进入 `/docs/third-party/`。左侧的“三方文档”只在介绍页展开。介绍页保留十二个常用项目，整张卡片打开项目首页，各版本号可单独点击。通过“查看全部项目”链接可返回首页文档区。

`pgweb/util/contexts.py` 的 `THIRD_PARTY_DOCS` 按项目标识引用 `PROJECTS_BY_SLUG`，只维护精选顺序与长简介。首页、侧栏和卡片共用同一套名称、链接和图标。文档中心的中文项目地址为 `https://doc.pg.center/<组件>/zh/`。图标来源见 [SOURCES.md](../media/img/docs/projects/SOURCES.md)，卡片样式见 `media/css/third-party-docs.css`。

## 旧地址兼容

旧 `/docs/patroni/`、`/docs/pgbouncer/`、`/docs/pgbackrest/` 及其版本、语言和章节地址统一 301 到各自中文文档首页。旧 pgBadger 阅读入口返回 404，新入口为介绍页上的外链卡片。sitemap 只收录介绍页，不收录第三方正文或兼容跳转地址。

## 2026-09-09 撤回与归档

本次撤回 `doc_project`、`doc_revision`、`doc_page` 三张独立表及其 identity 序列、模型、导入工具、阅读页、专用静态资源和附件。两端均通过 Django 反向执行 `docs.0005_ecosystem_documentation`，再移除其迁移定义，docs 的迁移终点回到 `0004_docpageredirect`。没有使用 `DROP ... CASCADE`。PostgreSQL 核心手册与 `pgext` 扩展目录继续使用原有表。

归档位置：

- 本地：`tmp/ecosystem-rollback-20260909T014349Z/`，包含 `local/` 与取回的 `production/`。
- 生产：`/data/app/pgweb/tmp/ecosystem-rollback-20260909T014349Z/production/`。

每端均包含：

- `ecosystem.dump`：三表完整数据与结构的 PostgreSQL 自定义格式备份。
- `schema.sql`：从备份提取的 DDL，包括索引、约束及序列。
- `files/`：撤回前的模型、迁移、SQL 定义与该端实际存在的实现文件和附件。
- `database-before.json`：撤回前各表行数与逐行内容摘要；两端均为 6 个项目、12 个版本/语言记录、424 篇文档。
- `django-metadata.json`：三种已撤回模型对应的 ContentType 与权限。
- `sha256.json`、`archive-list.txt`：备份文件校验值与归档目录。
- `preexisting.patch`：开始操作时的修改快照；不应整体覆盖回当前工作区。

两份 `ecosystem.dump` 已分别恢复到一次性本地数据库，逐表行数和内容 SHA-256 均与原库一致，恢复结果在 `restore-verification.json`。其他表的前后内容摘要另行核验。

## 如需恢复旧实现

1. 从所需端的 `files/` 选择恢复迁移 `0005`、三种模型和相应实现，合并期间新增的修改。生产端原先只加载过数据，尚未部署阅读页；完整阅读实现位于本地归档。
2. 使用该端 Django 配置运行 `manage.py migrate docs 0005` 创建空表。再以同一数据库身份运行 `pg_restore --data-only --single-transaction --exit-on-error --no-owner --no-privileges --dbname=pgweb ecosystem.dump`；单个事务使可延迟外键在三表全部加载后校验。不要向非空表重复加载。
3. Django 会重新创建 ContentType 和权限；如需保留旧 ID，先检查有无 ID 冲突，再使用归档的元数据，避免覆盖后续新增模型。
4. 对照 `database-before.json` 核验数据，按需恢复附件，并检查迁移、页面和索引入口后重启应用。

在尚未执行撤回的其他环境中，先导出并恢复校验三表备份，再运行 `manage.py migrate docs 0004`，最后部署删除 `0005` 的代码。不要先删迁移文件再尝试反向迁移。
