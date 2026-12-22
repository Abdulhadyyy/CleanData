import json
import logging


def record(action, uid, **counts):
    logging.getLogger("uvicorn.error").info(
        json.dumps(dict(action=action, id=uid, **counts))
    )
