from django.db.backends.mysql.base import DatabaseWrapper as MySQLDatabaseWrapper
from django.db.backends.mysql.features import DatabaseFeatures as MySQLDatabaseFeatures
from django.utils.functional import cached_property


class DatabaseFeatures(MySQLDatabaseFeatures):
    """Allow TiDB Cloud's MySQL-8.0.11 compatibility version on Django 6.1."""

    @cached_property
    def minimum_database_version(self):
        if self.connection.mysql_is_mariadb:
            return (10, 11)
        server_info = (getattr(self.connection, "mysql_server_info", "") or "").lower()
        has_ssl = bool(self.connection.settings_dict.get("OPTIONS", {}).get("ssl"))
        if "tidb" in server_info or has_ssl:
            return (8, 0, 11)
        return (8, 4)


class DatabaseWrapper(MySQLDatabaseWrapper):
    features_class = DatabaseFeatures
