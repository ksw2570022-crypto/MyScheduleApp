# shifts/templatetags/shifts_extras.py
#(日付オブジェクトをキーとして、対応するシフトや支払いのリストを取得するためのカスタムテンプレート)

from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """
    テンプレート内で辞書からキーに対応する値を取得するために使用する。
    例: dict|get_item:key
    """
    # 日付オブジェクト (datetime.date) をキーとして使用する場合、
    # Djangoは辞書検索を試みるが、文字列に変換して再検索することで確実に値を取得する
    try:
        # キーがdatetime.dateオブジェクトの場合、Y-m-d形式の文字列に変換して検索
        key_str = key.strftime('%Y-%m-%d')
        return dictionary.get(key_str)
    except AttributeError:
        # キーが既に文字列や数値の場合、そのまま検索
        return dictionary.get(key)
    except Exception:
        # その他のエラー発生時は None を返す
        return None