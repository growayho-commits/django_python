from .buyer_action_service import CatalogueBuyerService
from .workspace_extras_service import CatalogueWorkspaceService


class CataloguePortalService(CatalogueWorkspaceService, CatalogueBuyerService):
    pass
