"""Padrões GoF Strategy e Factory para regras por perfil de usuário no EJFlow."""
from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Any

import pandas as pd


class AcessoNegadoPerfilError(PermissionError):
    """Erro levantado quando o perfil do usuário não possui permissão para o recurso."""


class PerfilStrategy(ABC):
    """Interface (Strategy) que define regras de escopo, filtragem e auditoria por perfil."""

    tipo: str
    tabela_usuario: str
    label_usuario: str
    acesso_irrestrito: bool = False
    expor_clientes_em_projetos: bool = True

    @staticmethod
    def _copiar_tabelas(
        d: dict[str, pd.DataFrame], *, limpar_admins: bool = False
    ) -> dict[str, pd.DataFrame]:
        filtered = {k: v.copy() for k, v in d.items()}
        if limpar_admins:
            filtered['admins'] = (
                filtered['admins'].iloc[0:0].copy()
                if 'admins' in filtered
                else pd.DataFrame(columns=['id', 'nome', 'email', 'senha'])
            )
        return filtered

    @abstractmethod
    def filtrar_dados(
        self, d: dict[str, pd.DataFrame], usuario: dict[str, Any] | None
    ) -> dict[str, pd.DataFrame]:
        """Restringe os DataFrames normalizados conforme o perfil do usuário."""

    @abstractmethod
    def obter_escopo(
        self, db: Any, usuario: dict[str, Any], da: Any
    ) -> dict[str, set[int]]:
        """Retorna os IDs de empresas, projetos e tarefas acessíveis pelo usuário."""

    @abstractmethod
    def obter_registro(
        self, db: Any, usuario_id: int, da: Any
    ) -> dict[str, Any] | None:
        """Busca o registro do usuário na tabela correspondente ao perfil."""

    def executar_auditoria(
        self, d: dict[str, pd.DataFrame], da: Any
    ) -> list[tuple[str, int]]:
        """Executa a auditoria de qualidade de dados adequada ao perfil."""
        return da.data_quality(d)

    def validar_acesso_recurso(self, recurso: str, *, detalhado: bool = False) -> None:
        """Valida acesso geral a um recurso; lança AcessoNegadoPerfilError se proibido."""
        return None

    def filtrar_clientes(
        self,
        db: Any,
        usuario: dict[str, Any],
        clientes: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        """Filtra a lista de clientes visível ao usuário."""
        return clientes

    def filtrar_membros(
        self,
        db: Any,
        usuario: dict[str, Any],
        membros: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        """Filtra a lista de membros visível ao usuário."""
        return membros

    def filtrar_tarefas(
        self,
        db: Any,
        usuario: dict[str, Any],
        tarefas: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        """Filtra a lista de tarefas visível ao usuário."""
        return tarefas

    def filtrar_demandas(
        self,
        db: Any,
        usuario: dict[str, Any],
        demandas: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        """Filtra a lista de demandas visível ao usuário."""
        return demandas

    def filtrar_demandas_do_projeto(
        self, usuario: dict[str, Any] | None, demandas: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        """Filtra demandas associadas a um projeto conforme o perfil."""
        return demandas

    def pode_acessar_tarefa(
        self, db: Any, usuario: dict[str, Any], tarefa: dict[str, Any], da: Any
    ) -> bool:
        """Indica se o usuário tem permissão para acessar uma tarefa específica."""
        return True


class AdminStrategy(PerfilStrategy):
    """Estratégia para administradores (acesso irrestrito)."""

    tipo = 'admin'
    tabela_usuario = 'admins'
    label_usuario = 'Administrador'
    acesso_irrestrito = True
    expor_clientes_em_projetos = True

    def filtrar_dados(
        self, d: dict[str, pd.DataFrame], usuario: dict[str, Any] | None
    ) -> dict[str, pd.DataFrame]:
        return self._copiar_tabelas(d, limpar_admins=False)

    def obter_escopo(
        self, db: Any, usuario: dict[str, Any], da: Any
    ) -> dict[str, set[int]]:
        return {'company_ids': set(), 'project_ids': set(), 'task_ids': set()}

    def obter_registro(
        self, db: Any, usuario_id: int, da: Any
    ) -> dict[str, Any] | None:
        return da.obter_admin(db, usuario_id)


class ChefeStrategy(PerfilStrategy):
    """Estratégia para o perfil chefe (restrito à própria empresa e seus projetos)."""

    tipo = 'chefe'
    tabela_usuario = 'membros'
    label_usuario = 'Membro'
    acesso_irrestrito = False
    expor_clientes_em_projetos = True

    def filtrar_dados(
        self, d: dict[str, pd.DataFrame], usuario: dict[str, Any] | None
    ) -> dict[str, pd.DataFrame]:
        filtered = self._copiar_tabelas(d, limpar_admins=True)
        mp = filtered.get(
            'membro_projeto', pd.DataFrame(columns=['id_projeto', 'id_membro'])
        )
        emp_id = usuario.get('id_empresa') if usuario else None
        filtered['empresas'] = filtered['empresas'][
            filtered['empresas']['id'] == emp_id
        ].copy()
        filtered['projetos'] = filtered['projetos'][
            filtered['projetos']['id_empresa'] == emp_id
        ].copy()
        p_ids = filtered['projetos']['id'].dropna().tolist()
        filtered['membros'] = filtered['membros'][
            filtered['membros']['id_empresa'] == emp_id
        ].copy()
        filtered['sprints'] = filtered['sprints'][
            filtered['sprints']['id_projeto'].isin(p_ids)
        ].copy()
        filtered['tarefas'] = filtered['tarefas'][
            filtered['tarefas']['id_projeto'].isin(p_ids)
        ].copy()
        filtered['demanda'] = filtered['demanda'][
            filtered['demanda']['id_projeto'].isin(p_ids)
        ].copy()
        cli_ids = set(filtered['demanda']['id_cliente'].dropna().tolist())
        if 'id_empresa' in filtered['clientes'].columns:
            mask_cli = (filtered['clientes']['id_empresa'] == emp_id) | (
                filtered['clientes']['id'].isin(cli_ids)
            )
            filtered['clientes'] = filtered['clientes'][mask_cli].copy()
        else:
            filtered['clientes'] = filtered['clientes'][
                filtered['clientes']['id'].isin(cli_ids)
            ].copy()
        filtered['membro_projeto'] = mp[mp['id_projeto'].isin(p_ids)].copy()
        return filtered

    def obter_escopo(
        self, db: Any, usuario: dict[str, Any], da: Any
    ) -> dict[str, set[int]]:
        emp_id = int(usuario.get('id_empresa') or -1)
        projetos_emp = {
            int(p['id']) for p in da.listar_projetos(db, id_empresa=emp_id)
        }
        return {
            'company_ids': {emp_id} if emp_id >= 0 else set(),
            'project_ids': projetos_emp,
            'task_ids': set(),
        }

    def obter_registro(
        self, db: Any, usuario_id: int, da: Any
    ) -> dict[str, Any] | None:
        return da.obter_membro(db, usuario_id)

    def filtrar_clientes(
        self,
        db: Any,
        usuario: dict[str, Any],
        clientes: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        emp_id = int(usuario.get('id_empresa') or -1)
        p_ids = self.obter_escopo(db, usuario, da)['project_ids']
        cli_dem = {
            int(d['id_cliente'])
            for d in da.listar_demandas(db)
            if int(d['id_projeto']) in p_ids
        }
        return [
            c
            for c in clientes
            if c.get('id_empresa') == emp_id or int(c['id']) in cli_dem
        ]

    def filtrar_membros(
        self,
        db: Any,
        usuario: dict[str, Any],
        membros: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        emp_id = int(usuario.get('id_empresa') or -1)
        return [m for m in membros if int(m['id_empresa']) == emp_id]

    def filtrar_tarefas(
        self,
        db: Any,
        usuario: dict[str, Any],
        tarefas: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        p_ids = self.obter_escopo(db, usuario, da)['project_ids']
        return [t for t in tarefas if int(t['id_projeto']) in p_ids]

    def filtrar_demandas(
        self,
        db: Any,
        usuario: dict[str, Any],
        demandas: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        p_ids = self.obter_escopo(db, usuario, da)['project_ids']
        return [d for d in demandas if int(d['id_projeto']) in p_ids]

    def pode_acessar_tarefa(
        self, db: Any, usuario: dict[str, Any], tarefa: dict[str, Any], da: Any
    ) -> bool:
        p_ids = self.obter_escopo(db, usuario, da)['project_ids']
        return int(tarefa['id_projeto']) in p_ids


class MembroStrategy(PerfilStrategy):
    """Estratégia para o perfil membro (restrito às próprias tarefas e projetos alocados)."""

    tipo = 'membro'
    tabela_usuario = 'membros'
    label_usuario = 'Membro'
    acesso_irrestrito = False
    expor_clientes_em_projetos = False

    def filtrar_dados(
        self, d: dict[str, pd.DataFrame], usuario: dict[str, Any] | None
    ) -> dict[str, pd.DataFrame]:
        filtered = self._copiar_tabelas(d, limpar_admins=True)
        mp = filtered.get(
            'membro_projeto', pd.DataFrame(columns=['id_projeto', 'id_membro'])
        )
        uid = usuario.get('id') if usuario else None
        emp_id = usuario.get('id_empresa') if usuario else None
        filtered['empresas'] = filtered['empresas'][
            filtered['empresas']['id'] == emp_id
        ].copy()
        proj_emp = filtered['projetos'][
            filtered['projetos']['id_empresa'] == emp_id
        ].copy()
        proj_emp_ids = proj_emp['id'].dropna().tolist()
        mp_m = mp[
            (mp['id_membro'] == uid) & (mp['id_projeto'].isin(proj_emp_ids))
        ].copy()
        tasks_m = filtered['tarefas'][
            (filtered['tarefas']['id_membro'] == uid)
            & (filtered['tarefas']['id_projeto'].isin(proj_emp_ids))
        ].copy()
        p_ids = sorted(
            set(mp_m['id_projeto'].dropna().tolist())
            | set(tasks_m['id_projeto'].dropna().tolist())
        )
        filtered['projetos'] = proj_emp[proj_emp['id'].isin(p_ids)].copy()
        filtered['sprints'] = filtered['sprints'][
            filtered['sprints']['id_projeto'].isin(p_ids)
        ].copy()
        filtered['tarefas'] = tasks_m
        filtered['membros'] = filtered['membros'][
            (filtered['membros']['id'] == uid)
            & (filtered['membros']['id_empresa'] == emp_id)
        ].copy()
        filtered['membro_projeto'] = mp_m
        filtered['demanda'] = filtered['demanda'].iloc[0:0].copy()
        filtered['clientes'] = filtered['clientes'].iloc[0:0].copy()
        return filtered

    def obter_escopo(
        self, db: Any, usuario: dict[str, Any], da: Any
    ) -> dict[str, set[int]]:
        uid = int(usuario['id'])
        emp_id = int(usuario.get('id_empresa') or -1)
        projetos_emp = {
            int(p['id']) for p in da.listar_projetos(db, id_empresa=emp_id)
        }
        mp_proj = {
            int(r['id_projeto'])
            for r in da.listar_membro_projeto(db, id_membro=uid)
            if int(r['id_projeto']) in projetos_emp
        }
        tasks_m = [
            t
            for t in da.listar_tarefas(db)
            if t.get('id_membro') is not None
            and int(t['id_membro']) == uid
            and int(t['id_projeto']) in projetos_emp
        ]
        task_proj = {int(t['id_projeto']) for t in tasks_m}
        return {
            'company_ids': {emp_id} if emp_id >= 0 else set(),
            'project_ids': mp_proj | task_proj,
            'task_ids': {int(t['id']) for t in tasks_m},
        }

    def obter_registro(
        self, db: Any, usuario_id: int, da: Any
    ) -> dict[str, Any] | None:
        return da.obter_membro(db, usuario_id)

    def validar_acesso_recurso(self, recurso: str, *, detalhado: bool = False) -> None:
        if recurso == 'clientes':
            msg = (
                'Membros não possuem acesso a dados de clientes.'
                if detalhado
                else 'Membros não possuem acesso à lista de clientes.'
            )
            raise AcessoNegadoPerfilError(msg)
        if recurso == 'demandas':
            raise AcessoNegadoPerfilError(
                'Membros não possuem acesso à tabela de demandas.'
            )

    def filtrar_membros(
        self,
        db: Any,
        usuario: dict[str, Any],
        membros: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        uid = int(usuario['id'])
        emp_id = int(usuario.get('id_empresa') or -1)
        return [
            m
            for m in membros
            if int(m['id']) == uid and int(m['id_empresa']) == emp_id
        ]

    def filtrar_tarefas(
        self,
        db: Any,
        usuario: dict[str, Any],
        tarefas: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        t_ids = self.obter_escopo(db, usuario, da)['task_ids']
        return [t for t in tarefas if int(t['id']) in t_ids]

    def pode_acessar_tarefa(
        self, db: Any, usuario: dict[str, Any], tarefa: dict[str, Any], da: Any
    ) -> bool:
        t_ids = self.obter_escopo(db, usuario, da)['task_ids']
        return int(tarefa['id']) in t_ids


class ClienteStrategy(PerfilStrategy):
    """Estratégia para o perfil cliente (restrito às suas demandas e índices qualitativos)."""

    tipo = 'cliente'
    tabela_usuario = 'clientes'
    label_usuario = 'Cliente'
    acesso_irrestrito = False
    expor_clientes_em_projetos = True

    def filtrar_dados(
        self, d: dict[str, pd.DataFrame], usuario: dict[str, Any] | None
    ) -> dict[str, pd.DataFrame]:
        filtered = self._copiar_tabelas(d, limpar_admins=True)
        mp = filtered.get(
            'membro_projeto', pd.DataFrame(columns=['id_projeto', 'id_membro'])
        )
        uid = usuario.get('id') if usuario else None
        demanda_c = filtered['demanda'][filtered['demanda']['id_cliente'] == uid].copy()
        p_ids = demanda_c['id_projeto'].dropna().unique().tolist()
        filtered['demanda'] = demanda_c
        filtered['projetos'] = filtered['projetos'][
            filtered['projetos']['id'].isin(p_ids)
        ].copy()
        c_ids = filtered['projetos']['id_empresa'].dropna().unique().tolist()
        filtered['empresas'] = filtered['empresas'][
            filtered['empresas']['id'].isin(c_ids)
        ].copy()
        filtered['sprints'] = filtered['sprints'][
            filtered['sprints']['id_projeto'].isin(p_ids)
        ].copy()
        filtered['tarefas'] = filtered['tarefas'][
            filtered['tarefas']['id_projeto'].isin(p_ids)
        ].copy()
        filtered['clientes'] = filtered['clientes'][
            filtered['clientes']['id'] == uid
        ].copy()
        filtered['membros'] = filtered['membros'].iloc[0:0].copy()
        filtered['membro_projeto'] = mp.iloc[0:0].copy()
        return filtered

    def obter_escopo(
        self, db: Any, usuario: dict[str, Any], da: Any
    ) -> dict[str, set[int]]:
        uid = int(usuario['id'])
        demandas = da.listar_demandas(db, id_cliente=uid)
        p_ids = {int(d['id_projeto']) for d in demandas}
        c_ids = {
            int(p['id_empresa'])
            for p in da.listar_projetos(db)
            if int(p['id']) in p_ids
        }
        return {'company_ids': c_ids, 'project_ids': p_ids, 'task_ids': set()}

    def obter_registro(
        self, db: Any, usuario_id: int, da: Any
    ) -> dict[str, Any] | None:
        return da.obter_cliente(db, usuario_id)

    def executar_auditoria(
        self, d: dict[str, pd.DataFrame], da: Any
    ) -> list[tuple[str, int]]:
        return da.qualidade_cliente(d)

    def validar_acesso_recurso(self, recurso: str, *, detalhado: bool = False) -> None:
        if recurso == 'membros':
            msg = (
                'Clientes não possuem acesso a dados de membros.'
                if detalhado
                else 'Clientes não possuem acesso à lista de membros.'
            )
            raise AcessoNegadoPerfilError(msg)
        if recurso == 'tarefas':
            raise AcessoNegadoPerfilError(
                'Clientes possuem acesso apenas a índices qualitativos.'
            )

    def filtrar_clientes(
        self,
        db: Any,
        usuario: dict[str, Any],
        clientes: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        uid = int(usuario['id'])
        return [c for c in clientes if int(c['id']) == uid]

    def filtrar_demandas(
        self,
        db: Any,
        usuario: dict[str, Any],
        demandas: list[dict[str, Any]],
        da: Any,
    ) -> list[dict[str, Any]]:
        uid = int(usuario['id'])
        return [d for d in demandas if int(d['id_cliente']) == uid]

    def filtrar_demandas_do_projeto(
        self, usuario: dict[str, Any] | None, demandas: list[dict[str, Any]]
    ) -> list[dict[str, Any]]:
        if usuario is None:
            return demandas
        uid = int(usuario['id'])
        return [d for d in demandas if int(d['id_cliente']) == uid]

    def pode_acessar_tarefa(
        self, db: Any, usuario: dict[str, Any], tarefa: dict[str, Any], da: Any
    ) -> bool:
        return False


class PerfilStrategyFactory:
    """Factory responsável por instanciar a estratégia correspondente ao perfil."""

    _ESTRATEGIAS: dict[str, type[PerfilStrategy]] = {
        'admin': AdminStrategy,
        'chefe': ChefeStrategy,
        'membro': MembroStrategy,
        'cliente': ClienteStrategy,
    }

    @classmethod
    def registrar(cls, tipo: str, estrategia_cls: type[PerfilStrategy]) -> None:
        """Registra uma nova estratégia para um tipo de perfil."""
        chave = str(tipo).strip().lower()
        if not chave:
            raise ValueError('O tipo de perfil não pode ser vazio.')
        if not isinstance(estrategia_cls, type) or not issubclass(
            estrategia_cls, PerfilStrategy
        ):
            raise TypeError(
                'A estratégia registrada deve herdar de PerfilStrategy.'
            )
        cls._ESTRATEGIAS[chave] = estrategia_cls

    @classmethod
    def tipos_registrados(cls) -> tuple[str, ...]:
        """Retorna os nomes dos perfis atualmente registrados na factory."""
        return tuple(cls._ESTRATEGIAS.keys())

    @classmethod
    def criar(cls, tipo: str) -> PerfilStrategy:
        """Cria a estratégia correspondente ao nome do perfil informado."""
        chave = str(tipo).strip().lower()
        estrategia_cls = cls._ESTRATEGIAS.get(chave)
        if estrategia_cls is None:
            raise ValueError(f"Perfil de usuário desconhecido: '{tipo}'.")
        return estrategia_cls()

    @classmethod
    def criar_para_usuario(cls, usuario: dict[str, Any] | None) -> PerfilStrategy:
        """Cria a estratégia adequada para o dicionário de usuário autenticado (ou anônimo)."""
        if usuario is None:
            return AdminStrategy()
        return cls.criar(str(usuario.get('tipo') or ''))
