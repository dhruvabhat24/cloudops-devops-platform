import json 
import uuid
from datetime import datetime, timezone

SEVERITIES = ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
STATUSES = ["OPEN", "IN_PROGRESS", "RESOLVED"]

def reply(code, data):
    return {
        "statusCode": code,
        "headers": { "Content-Type": "application/json" },
        "body": json.dumps(data)
    }

def get_table():
    import boto3
    return boto3.resource("dynamodb").Table("cloudops-incidents")

def lambda_handler(event, context, table=None):
    path =event.get("rawPath", "/")
    method = event.get("requestContext", {}).get(
        "http", {}
    ).get("method", "GET")

    if method == "GET" and path == "/health":
        return reply(200, {
            "status": "healthy",
            "service": "cloudops-api"
        })

    try:
        if table is None:
            table = get_table()

        if method == "GET" and path == "/incidents":
            items = table.scan(Limit=25).get("Items", [])
            return reply(200, {"incidents": items})

        if method == "POST" and path == "/incidents":
            data = json.loads(event.get("body") or "{}")
            title = data.get("title")
            severity = data.get("severity")

            if (not isinstance(title, str)
                or not title.strip()
                or len(title.strip()) > 120
                or severity not in SEVERITIES):
                return reply(400, {"error": "Invalid incident"})

            item = { 
                
                "incidentID": str(uuid.uuid4()),
                "title": title.strip(),
                "severity": severity,
                "status": "OPEN",
                "createdAt": datetime.now(timezone.utc).isoformat()
            }

            table.put_item(
                Item=item,
                ConditionExpression=(
                    "attribute_not_exists(incidentID)"
                )
            )
            return reply(201, item)
        parts = path.strip("/").split("/")

        if len(parts) == 2 and parts[0] == "incidents":
            incident_id = parts[1]
            
            if method == "GET":
                item = table.get_item(
                    Key={"incidentID": incident_id}
                ).get("Item")

                if item is None:
                    return reply(404, {"error": "Incident not found"})
                return reply(200, item)

            if method == "PATCH":
                data = json.loads(event.get("body") or "{}")
                status = data.get("status")

                if status not in STATUSES:
                    return reply(400, {"error": "Invalid status"})

                item = table.update_item(
                    Key={"incidentID": incident_id},
                    UpdateExpression="SET #s = :s",
                    ConditionExpression="attribute_exists(incidentID)",
                    ExpressionAttributeNames={"#s": "status"},
                    ExpressionAttributeValues={":s": status},
                    ReturnValues="ALL_NEW"
                )
                return reply(200, item.get("Attributes"))

        return reply(404, {"error": "Not found"})
    except (ValueError, TypeError, AttributeError):
        return reply(400, {"error": "Invalid JSON body"})

    except Exception as error:
        if (
            error.__class__.__name__ == "ConditionalCheckFailedException"
            or getattr(error, "response", {})
            .get("Error", {})
            .get("Code")
            == "ConditionalCheckFailedException"
        ):
            return reply(404, {"error": "Incident not found"})

        print("API error:", type(error).__name__, error)
        return reply(500, {"error": "Internal server error"})        


if __name__ == "__main__":
    test_event ={ 
        "rawPath": "/health",
        "requestContext": {
            "http": {
                "method": "GET"
            }
        }
    }

    result = lambda_handler(test_event, None)
    print(result)