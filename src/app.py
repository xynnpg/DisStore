from __future__ import annotations

from dataclasses import dataclass

from .auth import AuthSvc
from .cfg import Cfg, incarca_cfg
from .disc import DiscApi
from .stoc import StocSvc


@dataclass
class AppDis:
    cfg: Cfg
    api: DiscApi
    auth: AuthSvc
    stoc: StocSvc

    @classmethod
    def din_env(cls) -> "AppDis":
        cfg = incarca_cfg()
        api = DiscApi(tkn=cfg.tkn_disc, id_gld=cfg.id_gld)
        auth = AuthSvc(api=api, cfg=cfg)
        stoc = StocSvc(api=api, cfg=cfg)
        return cls(cfg=cfg, api=api, auth=auth, stoc=stoc)

