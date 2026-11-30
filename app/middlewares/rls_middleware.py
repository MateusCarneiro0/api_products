from ..db import current_token
from ..utils.jwt_utils import get_identify_token
from flask import g
from sqlalchemy import event, Engine,text


def add_token_in_context():
    cookie = get_identify_token(is_acess_token=True)

    if not cookie:
        return

    g.current_token = current_token.set(cookie)


def reset_context(exception=None):
    reset_token = g.pop("current_token", None)

    if reset_token is not None:
        current_token.reset(reset_token)


@event.listens_for(Engine, "before_cursor_execute")
def receive_before_cursor_execute(
    session, cursor, context, statement, parameters, executemany
):
    current_user = current_token.get()
    if current_user is not None:
        cursor.execute(
            "SET app.current_id = %s", (str(current_user),)
        )
