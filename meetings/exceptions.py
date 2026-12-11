from rest_framework.exceptions import APIException


class RevisionConflict(APIException):

    status_code = 409
    default_detail = (
        'This meeting has been changed '
        'by another device.'
    )
    default_code = 'revision_conflict'
