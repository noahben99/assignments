from esxp_requests.get_delivery_route_suffix import get_delivery_route


def get_route(
    tracking_number: str,
    route_suffix: str
):
    response = get_delivery_route(
        trackingNumber=tracking_number,
        routeSuffix=route_suffix
    )

    return response["json"]