"""Вывод вычисленной конфигурации в формате YAML (библиотека PyYAML)."""

import yaml


class PlainDumper(yaml.SafeDumper):
    """Сериализатор без якорей и ссылок: каждое значение пишется целиком."""

    def ignore_aliases(self, data):
        """Запретить якоря &id/*id для повторяющихся объектов."""
        return True


def to_yaml(value):
    """Вернуть текст YAML; порядок ключей сохраняется как во входе."""
    return yaml.dump(value, Dumper=PlainDumper, allow_unicode=True,
                     sort_keys=False, default_flow_style=False)
