from dataverse_crud.crud_operations import get_engagements as get_engagements_from_crud, get_engagement,get_engagement as get_engagement_from_crud


OWNER_ID = "ff8be15f-ab45-f111-88b5-000d3a9b7833"

def get_engagements():
    return get_engagements_from_crud(OWNER_ID)

def get_engagement(asc_dispatchid: str):
    return get_engagement_from_crud(asc_dispatchid)
