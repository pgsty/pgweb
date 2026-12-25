"""中文文档入口，按 https://doc.pg.center/zh/ 的项目目录维护。"""


def project_logo(slug):
    """首页和三方文档页按项目标识共用图标，显示名可以不同。"""
    if slug == 'postgresql':
        return '/media/img/misc/Postgresql_elephant.svg'
    png = {'orioledb', 'openhalo', 'pgbadger', 'pg_exporter', 'pgadmin', 'age', 'documentdb', 'pg_search'}
    extension = 'png' if slug in png else 'svg'
    return f'/media/img/docs/projects/{slug}.{extension}'


def _project(slug, title, summary, link, *editions):
    return {
        'title': title,
        'summary': summary,
        'logo': project_logo(slug),
        'link': link,
        'editions': editions,
        'external': link.startswith('https://'),
    }


def _manual(slug, title, summary, version, folder=None):
    """文档中心的版本目录有时只取主次版本号。"""
    link = f'https://doc.pg.center/{slug}/zh/'
    return _project(slug, title, summary, link, (version, f'{link}{folder or version}/'))


PROJECT_GROUPS = [
    {
        'key': 'kernels', 'title': '数据库内核', 'icon': 'microchip',
        'projects': [
            _project('postgresql', 'PostgreSQL', '数据库核心手册',
                     '/docs/current/index.html', ('v19.0', '/docs/19/index.html')),
            _manual('ivorysql', 'IvorySQL', 'Oracle 兼容', 'v6.0'),
            _manual('babelfish', 'Babelfish', 'SQL Server 兼容', 'v6'),
            _manual('polardb', 'PolarDB', '共享存储集群', 'v17'),
            _manual('pg_tde', 'Percona TDE', '透明数据加密', 'v2.3'),
            _manual('orioledb', 'OrioleDB', '可插拔存储引擎', 'v1.10'),
            _manual('openhalo', 'OpenHalo', 'MySQL 协议兼容', 'v19.0'),
            _manual('agensgraph', 'AgensGraph', '属性图与 Cypher 查询', 'v2.18'),
            _manual('cloudberry', 'Cloudberry', 'MPP 并行分析', 'v2.2'),
            _manual('pgedge', 'pgEDGE Spock', '多主逻辑复制', 'v6.0'),
            _project('mimus', 'Mimus', '多协议数据库接入', 'https://mimus.pgsty.com/zh/',
                     ('v19.0.2', 'https://github.com/pgsty/mimus/releases/tag/v19.0.2')),
        ],
    },
    {
        'key': 'tools', 'title': '运维工具', 'icon': 'wrench',
        'projects': [
            _project('pigsty', 'Pigsty', '数据库部署与运维', 'https://doc.pigsty.io/zh/',
                     ('v4.7', 'https://doc.pigsty.io/v4.7/zh/docs/')),
            _manual('patroni', 'Patroni', '高可用与故障切换', 'v5.0.0', 'v5.0'),
            _manual('pgbouncer', 'PgBouncer', '数据库连接池', 'v1.26.2', 'v1.26'),
            _manual('pgbackrest', 'pgBackRest', '备份与恢复', 'v2.60.1', 'v2.60'),
            _manual('pgbadger', 'pgBadger', '数据库日志分析', 'v13.4', 'v13'),
            _project('pig', 'pig', '软件包管理命令行', 'https://pig.pgsty.com/zh/',
                     ('v1.14.1', 'https://pig.pgsty.com/zh/release/pig-1.14.1/')),
            _project('pg_exporter', 'PG Exporter', 'Prometheus 监控指标', 'https://exp.pgsty.com/zh/',
                     ('v1.8.0', 'https://github.com/pgsty/pg_exporter/blob/0feca3588bbb3768b06bed7777060fe71fb39f72/docs/content/release/v1.8.0.zh.md')),
            _project('haproxy', 'HAProxy', '代理与负载均衡', 'https://doc.pg.center/haproxy/zh/',
                     ('v3.4.10 LTS', 'https://doc.pg.center/haproxy/zh/v3.4/'),
                     ('v3.5.1', 'https://doc.pg.center/haproxy/zh/v3.5/')),
            _manual('etcd', 'etcd', '分布式键值存储', 'v3.7.5', 'v3.7'),
            _manual('pgadmin', 'pgAdmin', '图形化管理工具', 'v9.20'),
            _manual('pgdog', 'PgDog', '查询路由与分片', 'v0.1.69'),
        ],
    },
    {
        'key': 'extensions', 'title': '扩展', 'icon': 'puzzle-piece',
        'projects': [
            _manual('postgis', 'PostGIS', '地理空间数据', 'v3.7'),
            _manual('timescale', 'TimescaleDB', '时序数据分析', 'v2.32'),
            _manual('citus', 'Citus', '分布式表与查询', 'v15'),
            _manual('age', 'Apache AGE', 'Cypher 图查询', 'v1.8', 'pg18-v1.8'),
            _manual('documentdb', 'DocumentDB', 'BSON 文档数据', 'v1.2'),
            _manual('pg_search', 'pg_search', 'BM25 全文检索', 'v0.28'),
            _manual('pgroonga', 'PGroonga', '多语言全文检索', 'v4.1'),
            _manual('pg_anon', 'PG Anonymizer', '数据脱敏', 'v3.4'),
            _project('vchord', 'VectorChord', '向量与全文检索', 'https://vchord.pgsty.com/zh/',
                     ('v1.5.0', 'https://vchord.pgsty.com/zh/release/vchord-1.5.0/')),
            _project('mooncake', 'Mooncake', '列式存储与 Iceberg', 'https://mooncake.pgsty.com/zh/',
                     ('v0.3.4', 'https://mooncake.pgsty.com/zh/release/pg-mooncake-0.3.4/')),
            _project('pgsty', 'PGSTY SUITE', 'PGSTY 自研扩展', 'https://ext.pgsty.com/zh/',
                     ('v0.1', 'https://ext.pgsty.com/zh/')),
        ],
    },
]
