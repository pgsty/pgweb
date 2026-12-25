# PostgreSQL 中文手册导入与发布

中文源文在 `../pgdoc/zh/<大版本>/`。导入前先查最新交付报告和产物哈希；`zh/<版本>/html/`、`tmp/pdf/zh/` 可能仍是旧构建，不能仅凭路径选取。核对产物对应的源文件清单与当前源码，再固定本次 HTML/PDF 快照。

> 2026-09-26 全量重导：pgdoc 侧完成全角字符间假空格源头清理（`../pgdoc/bin/fix_cjk_spacing.py`，31 版共删约 33.9 万处，tag `pre-cjk-despace-20260926`），31 版 HTML 全量重建后按本文流程重导两端 docs 表并 `index_docs`；`pgweb/search/extract.py` 同步升级 body 全角相邻直连（PIPELINE_VERSION 4）。pgdoc 源改动后须先过 `fix_cjk_spacing.py --check zh/<版本>`（退出 0）再构建导入。

## 版本与位置

- PG10–19 使用同名的 `core_version.tree` / `docs.version`。
- PG20 开发快照使用上游约定的 `tree = 0`，网址为 `/docs/devel/`；`/docs/20/` 跳转到这里，检索使用 `pg20:`。实际开发版本号统一维护于 `pgweb/docs/versions.py`。
- PG19 软件与中文手册均已于 2026-11-19 更新为 `19.0`，为当前稳定版本；18.7、17.12、16.16、15.20 仍受支持，14.25 所属大版本已于 2026-11-12 结束支持。当前稳定手册由 `core_version.current` 决定。正式版发布与恢复验收见 [19.0 发布记录](docs-publication-19.0-20261119.md)。
- 手册正文和 SVG 从数据库读取。PDF 发布到 `https://repo.pigsty.cc/doc/postgresql/<大版本>/`。本站只链接 `postgresql-<大版本>-A4-zh_CN.pdf` 和 `postgresql-<大版本>-US-zh_CN.pdf`。开发版使用 `20` 目录，不能与 PG19 的 PDF 混用。

导入器按版本决定源文件编码：PG10 及以上和开发版按 UTF-8，PG9.x 及更早版本按旧工具链的 Latin-1 兼容路径处理。部分发布说明等 HTML 片段没有 XML 声明，因此不能用文件开头是否有 `<?xml ... encoding="UTF-8"?>` 来判断编码；该声明只用于选择 Tidy 的 XML 清理选项。导入后应抽查中文字符和页面哈希，避免把 UTF-8 内容按 Latin-1 解码后以乱码写入 `docs.content`。

## 导入

先备份本地和生产的 `docs`、`core_version`、`docsalias`、`docs_docpageredirect` 与派生搜索表，保存校验和。PDF 由 `repo.pigsty.cc` 独立保存，不随 Django 数据库或本站 `static/` 备份。导入工具通过 `pgweb.dbconfig` 读取当前 `pgweb/settings_local.py`，不再从 `tools/docs/docload.ini` 读取第二份 DSN。运行前核对连接目标与本地 Django 设置一致；不要将连接凭据写入报告。

```bash
.venv/bin/python tools/docs/docload.py 10 /path/to/frozen/10/html
# 对 PG11–19 重复上述步骤。
.venv/bin/python tools/docs/docload.py -g <上游源码提交> 0 /path/to/frozen/20/html
.venv/bin/python manage.py index_docs
```

导入按 `(version, file)` 原位更新，移除本版构建不再包含的文件，保留未变化页面的 ID。将本地导入后的文档数据固定导出，同步到生产时按同一键在事务内更新并核对每版记录数及内容摘要；同时同步 `docsloaded` 与开发源码提交。不覆盖新闻、用户、扩展目录等业务数据。别名、重定向表如有差异，应先核对具体记录。

## 中文 PDF 与历史插图

中文手册的两种纸型从 [Pigsty 仓库](https://repo.pigsty.cc/doc/postgresql/) 直接下载。更新时从 `../repo/doc/postgresql/<大版本>/` 取两份 `*-zh_CN.pdf`，核对标题、版本、纸型和页数。上传后完整下载，核对 HTTP 200、`application/pdf` 和源文件 SHA-256。按源文件字节数更新 [data/manual_pdfs.json](../data/manual_pdfs.json) 中对应版本的 `A4` 和 `US`，保留 `9.0` 等版本号的末尾零。文档首页、归档和版本百科共用这份清单和 [pgweb/docs/pdf.py](../pgweb/docs/pdf.py)，应用启动时读取清单。仅更新 PDF 和链接时无需导入手册、迁移数据库或重建索引。

首次切换在 r1 的 `/data/app/pgweb` 操作。

1. 备份涉及的应用文件和 `/etc/nginx/conf.d/pgsql-r1.conf`。部署代码、模板、清单和 `media/img/docs/manual/` 下的四张 GIF。执行 Django 检查并重启 `pgweb`。
2. 对照 [r1 站点配置](../tools/deploy/pgsql.cc/nginx/r1/pgsql-r1.conf)，将 `/files/documentation/` 交给 Django 处理，保留其他 `/files/` 的静态映射。执行 `nginx -t && systemctl reload nginx`。r9 沿用现有反代。
3. 验证文档首页、归档、版本百科及旧链接。旧 PDF 地址 301 到对应版本和纸型的中文完整手册，未标纸型的 7.1 分册使用 A4。早期手册的 `/docs/<版本>/` 和 `/files/documentation/html/<版本>/` 下的 GIF 按文件名跳转至共用插图。
4. 验收通过后，将 `static/documentation/` 移到站点目录外的回退备份，复查下载和插图。以后发布无需同步这棵目录。回退时先恢复旧目录，再恢复原配置和应用文件，检查并重启服务。

## 发布与检索

手册正文更新后，在 r1 的 `/data/app/pgweb` 按需安装依赖、应用待执行的迁移，运行 `manage.py index_docs` 更新检索，再重启 `pgweb`。文档检索来自 `docs`，包括 PG10–19 与 PG20 开发快照；索引数据可以直接从文档重新生成，无需复制本地派生表。

生产页面就绪后运行站内爬虫：

```bash
cd /data/app/pgweb/tools/search/crawler
../../../.venv/bin/python -u webcrawler.py
```

爬虫读取当前目录的 `search.ini`，通过 `local_baseurl` 获取主 sitemap 和包含开发快照的内部 sitemap，更新 `webpages.fti`。已有的 `webpages_fti_idx` GIN 索引会自动更新；完成后核查索引有效性、执行 `ANALYZE webpages`，并验证 `/search/?site=1`。不要重复运行整个 `tools/search/sql/indexes.sql` 删除重建无关索引。

验收包括每版手册首页和正文、开发版路由、受影响版本的中文 A4/US PDF 链接和文件大小、文档检索及结果锚点、站内全文检索，以及两端文档内容摘要一致性。文档检索使用中文分词；原有站内爬虫的 `public.pg` 配置以英文分词为主，不能把它等同于文档检索的中文分词能力。

## 2026-11-13 最终审校批次

本批源译文提交为 pgdoc `b9f0e7232f60f380d642ac9b99226606c254b552`。六版 HTML、A4/US PDF 已按最终源码重新构建，并以冻结产物校验值入库。PG14/15 的发行说明保留在 `release.html`；导入、版本比较和独立发行说明页按 `RELEASE-*` 锚点提取，不假设一定存在独立文件。

引用更新使用 `tools/docs/apply_reference_delta.py --before <基线目录> --after <审阅后的目录> --receipt <回执>`，默认在事务内核验后回滚，明确加 `--write` 才提交。只更新基线与目标之间实际变化的字段；遇到并行编辑冲突即停止。更新后重建相应 `index_docs` 栏目和站内全文索引，核验真实页面及 PDF 下载字节。冻结目录与本地验证回执位于 `tmp/docs-update-20261113/`；生产发布方案见 [本批发布记录](docs-release-20261113.md)。
