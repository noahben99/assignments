from esxp_requests.get_delivery_route_suffix import get_delivery_route
from esxp_requests.get_labor import get_labor as _get_labor

# def get_route(
#     tracking_number: str,
#     route_suffix: str
# ):
#     response = get_delivery_route(
#         trackingNumber=tracking_number,
#         routeSuffix=route_suffix
#     )

#     return response["json"]



# print("LOADED: services.esxp")

# from esxp_requests.get_delivery_route_suffix import get_delivery_route


def get_route(
    tracking_number: str,
    route_suffix: str
):
    print(
        f"CALLED: get_route("
        f"{tracking_number}, "
        f"{route_suffix})"
    )

    response = get_delivery_route(
        trackingNumber=tracking_number,
        routeSuffix=route_suffix
    )

    return response["json"]


def get_labor(
    request_id: int
):
    print(f"CALLING LABOR: {request_id}")

    response = _get_labor(
        request_id=request_id
    )

    print(
        f"LABOR ROWS: {len(response['json'])}"
    )

    return response["json"]