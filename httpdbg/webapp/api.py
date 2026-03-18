# -*- coding: utf-8 -*-
from json import JSONEncoder
import traceback
from typing import Any
from typing import Union

from httpdbg.records import HTTPRecords
from httpdbg.records import HTTPRecord


class RequestPayload(JSONEncoder):
    def default(self, req: HTTPRecord) -> dict[str, Any]:
        """TODO: Implement this function"""
        return {
            "id": req.id,
            "url": req.url,
            "netloc": req.netloc,
            "urlext": req.urlext,
            "status_code": req.status_code,
            "http100": req.http100,
            "protocol": req.protocol,
            "reason": req.reason,
            "verb": req.method,
            "tag": req.tag,
            "initiator_id": req.initiator_id,
            "group_id": req.group_id,
            "in_progress": req.in_progress,
            "is_server": not req.is_client,
            "tbegin": req.tbegin.isoformat(),
            "last_update": req.last_update.isoformat(),
        }


class RequestListPayload(JSONEncoder):
    def default(self, records: HTTPRecords):
        assert isinstance(
            records, HTTPRecords
        ), "This encoder works only for HTTPRecords object."

        payload: dict[str, dict[str, Union[str, dict]]] = {
            "session": {
                "id": records.session.id,
                "command_line": records.session.command_line,
                "tbegin": records.session.tbegin.isoformat(),
            },
            "requests": {},
            "initiators": {},
            "groups": {},
        }

        for id, req in records.requests.items():
            payload["requests"][id] = {
                "id": req.id,
                "url": req.url,
                "netloc": req.netloc,
                "urlext": req.urlext,
                "status_code": req.status_code,
                "http100": req.http100,
                "protocol": req.protocol,
                "reason": req.reason,
                "verb": req.method,
                "tag": req.tag,
                "initiator_id": req.initiator_id,
                "group_id": req.group_id,
                "in_progress": req.in_progress,
                "is_server": not req.is_client,
                "tbegin": req.tbegin.isoformat(),
                "last_update": req.last_update.isoformat(),
            }

        for id, initiator in records.initiators.items():
            payload["initiators"][id] = initiator.to_json(full=True)

        for id, group in records.groups.items():
            payload["groups"][id] = group.to_json()

        return payload
