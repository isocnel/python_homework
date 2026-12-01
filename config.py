class ConfigError(Exception):
    pass


class ConfigNotFoundError(ConfigError, FileNotFoundError):
    def __init__(self, path):
        self.path = path
        super().__init__(f"Config file not found: {path}")


class ConfigSyntaxError(ConfigError):
    def __init__(self, lineno, line):
        self.lineno = lineno
        self.line = line
        super().__init__(f"Syntax error at line {lineno}: {line}")


class MissingKeyError(ConfigError):
    def __init__(self, key):
        self.key = key
        super().__init__(f"Missing key: {key}")


class InvalidValueError(ConfigError, ValueError):
    def __init__(self, key, value, expected):
        self.key = key
        self.value = value
        self.expected = expected
        super().__init__(f"Invalid value for {key}: {value}")


def load_config(path, schema, strict=True):
    try:
        with open(path, encoding='utf-8') as f:
            lines = f.readlines()
    except FileNotFoundError as e:
        raise ConfigNotFoundError(path) from e

    values = {}
    errors = []

    for lineno, line in enumerate(lines, 1):
        line = line.strip()

        if not line or line.startswith('#'):
            continue

        if '=' not in line:
            errors.append(ConfigSyntaxError(lineno, line))
            continue

        key, value = line.split('=', 1)
        key = key.strip()
        value = value.strip()

        if not key:
            errors.append(ConfigSyntaxError(lineno, line))
            continue

        values[key] = value

    if strict and errors:
        raise errors[0]

    result = {}
    conversion_errors = []

    for key, expected in schema.items():
        if key not in values:
            conversion_errors.append(MissingKeyError(key))
            continue

        value = values[key]

        try:
            if expected == bool:
                v = value.lower()

                if v in ('true', 'yes', '1'):
                    result[key] = True
                elif v in ('false', 'no', '0'):
                    result[key] = False
                else:
                    raise ValueError("Invalid boolean")
            else:
                result[key] = expected(value)

        except (ValueError, TypeError) as e:
            conversion_errors.append(InvalidValueError(key, value, expected))
            conversion_errors[-1].__cause__ = e

    errors.extend(conversion_errors)

    if errors:
        if strict:
            raise errors[0]
        raise ExceptionGroup("Config errors", errors)

    return result

# from e сохраняет исходную ошибку в __cause__, благодаря чему можно узнать причину, по которой файл не удалось открыть. from None скрывает исходную ошибку, а в задании её нужно сохранить.
# При наследовании от OSError сообщение str(e) может формироваться по специальным правилам самого OSError из переданных аргументов. Поэтому в super().__init__() передается готовая строка
