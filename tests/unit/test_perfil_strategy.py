from types import SimpleNamespace
from unittest.mock import Mock

import pandas as pd
import pytest
from fastapi import HTTPException

from backend import api, data_access
from backend.perfil_strategy import (
    AcessoNegadoPerfilError,
    AdminStrategy,
    ChefeStrategy,
    ClienteStrategy,
    MembroStrategy,
    PerfilStrategy,
    PerfilStrategyFactory,
)


def _dados_normalizados_exemplo() -> dict[str, pd.DataFrame]:
    return {
        "empresas": pd.DataFrame(
            [
                {"id": 1, "nome": "EJ Alfa", "rep": "Ana"},
                {"id": 2, "nome": "EJ Beta", "rep": "Bruno"},
            ]
        ),
        "projetos": pd.DataFrame(
            [
                {"id": 10, "id_empresa": 1, "nome": "Proj 10", "descricao": "D10"},
                {"id": 11, "id_empresa": 1, "nome": "Proj 11", "descricao": "D11"},
                {"id": 20, "id_empresa": 2, "nome": "Proj 20", "descricao": "D20"},
            ]
        ),
        "membros": pd.DataFrame(
            [
                {
                    "id": 100,
                    "id_empresa": 1,
                    "nome": "Chefe 1",
                    "email": "chefe1@ej.com",
                    "cargo": "Dir",
                    "perfil": "chefe",
                },
                {
                    "id": 101,
                    "id_empresa": 1,
                    "nome": "Membro 1",
                    "email": "membro1@ej.com",
                    "cargo": "Dev",
                    "perfil": "membro",
                },
                {
                    "id": 102,
                    "id_empresa": 2,
                    "nome": "Membro 2",
                    "email": "membro2@ej.com",
                    "cargo": "Dev",
                    "perfil": "membro",
                },
            ]
        ),
        "clientes": pd.DataFrame(
            [
                {"id": 200, "nome": "Cli A", "email": "ca@cli.com", "id_empresa": 1},
                {"id": 201, "nome": "Cli B", "email": "cb@cli.com", "id_empresa": 2},
                {"id": 202, "nome": "Cli Ext", "email": "ce@cli.com", "id_empresa": 2},
            ]
        ),
        "demanda": pd.DataFrame(
            [
                {"id_projeto": 10, "id_cliente": 200},
                {"id_projeto": 11, "id_cliente": 202},
                {"id_projeto": 20, "id_cliente": 201},
            ]
        ),
        "sprints": pd.DataFrame(
            [
                {"id": 1, "id_projeto": 10, "isDone": 0},
                {"id": 2, "id_projeto": 11, "isDone": 1},
                {"id": 3, "id_projeto": 20, "isDone": 0},
            ]
        ),
        "tarefas": pd.DataFrame(
            [
                {"id": 1000, "id_projeto": 10, "id_sprint": 1, "id_membro": 101, "estado": "em_andamento"},
                {"id": 1001, "id_projeto": 11, "id_sprint": 2, "id_membro": 100, "estado": "concluida"},
                {"id": 1002, "id_projeto": 20, "id_sprint": 3, "id_membro": 102, "estado": "nao_iniciada"},
            ]
        ),
        "membro_projeto": pd.DataFrame(
            [
                {"id_projeto": 10, "id_membro": 101},
                {"id_projeto": 20, "id_membro": 102},
            ]
        ),
        "admins": pd.DataFrame(
            [{"id": 1, "nome": "Admin", "email": "admin@ej.com", "senha": "hash"}]
        ),
    }


def _da_fake() -> SimpleNamespace:
    return SimpleNamespace(
        listar_projetos=lambda _db, id_empresa=None: [
            p
            for p in [
                {"id": 10, "id_empresa": 1},
                {"id": 11, "id_empresa": 1},
                {"id": 20, "id_empresa": 2},
            ]
            if id_empresa is None or p["id_empresa"] == id_empresa
        ],
        listar_membro_projeto=lambda _db, id_membro=None: [
            r
            for r in [
                {"id_projeto": 10, "id_membro": 101},
                {"id_projeto": 20, "id_membro": 102},
            ]
            if id_membro is None or r["id_membro"] == id_membro
        ],
        listar_tarefas=lambda _db: [
            {"id": 1000, "id_projeto": 10, "id_membro": 101},
            {"id": 1001, "id_projeto": 11, "id_membro": 100},
            {"id": 1002, "id_projeto": 20, "id_membro": 102},
        ],
        listar_demandas=lambda _db, id_cliente=None: [
            d
            for d in [
                {"id_projeto": 10, "id_cliente": 200},
                {"id_projeto": 11, "id_cliente": 202},
                {"id_projeto": 20, "id_cliente": 201},
            ]
            if id_cliente is None or d["id_cliente"] == id_cliente
        ],
        obter_admin=lambda _db, uid: {"id": uid, "nome": "Admin"} if uid == 1 else None,
        obter_membro=lambda _db, uid: {"id": uid, "nome": "Membro"} if uid == 101 else None,
        obter_cliente=lambda _db, uid: {"id": uid, "nome": "Cliente"} if uid == 200 else None,
        data_quality=Mock(return_value=[("check_geral", 0)]),
        qualidade_cliente=Mock(return_value=[("check_cliente", 1)]),
    )


@pytest.mark.unit
@pytest.mark.parametrize(
    ("tipo", "classe_esperada"),
    [
        ("admin", AdminStrategy),
        (" ADMIN ", AdminStrategy),
        ("chefe", ChefeStrategy),
        ("membro", MembroStrategy),
        ("cliente", ClienteStrategy),
    ],
)
def test_factory_criar_estrategia_por_tipo(tipo, classe_esperada):
    estrategia = PerfilStrategyFactory.criar(tipo)
    assert isinstance(estrategia, classe_esperada)
    assert isinstance(estrategia, PerfilStrategy)


@pytest.mark.unit
def test_factory_criar_tipo_desconhecido_lanca_erro():
    with pytest.raises(ValueError):
        PerfilStrategyFactory.criar("visitante")


@pytest.mark.unit
def test_factory_criar_para_usuario():
    assert isinstance(PerfilStrategyFactory.criar_para_usuario(None), AdminStrategy)
    assert isinstance(PerfilStrategyFactory.criar_para_usuario({"id": 1, "tipo": "admin"}), AdminStrategy)
    assert isinstance(PerfilStrategyFactory.criar_para_usuario({"id": 2, "tipo": "chefe"}), ChefeStrategy)
    assert isinstance(PerfilStrategyFactory.criar_para_usuario({"id": 3, "tipo": "membro"}), MembroStrategy)
    assert isinstance(PerfilStrategyFactory.criar_para_usuario({"id": 4, "tipo": "cliente"}), ClienteStrategy)


@pytest.mark.unit
def test_factory_registrar_nova_estrategia_e_validar_tipo():
    class CustomStrategy(AdminStrategy):
        tipo = "auditor"

    with pytest.raises(TypeError):
        PerfilStrategyFactory.registrar("invalido", object)  # type: ignore[arg-type]

    with pytest.raises(ValueError):
        PerfilStrategyFactory.registrar("   ", CustomStrategy)

    original = dict(PerfilStrategyFactory._ESTRATEGIAS)
    try:
        PerfilStrategyFactory.registrar("Auditor", CustomStrategy)
        assert "auditor" in PerfilStrategyFactory.tipos_registrados()
        assert isinstance(PerfilStrategyFactory.criar("auditor"), CustomStrategy)
    finally:
        PerfilStrategyFactory._ESTRATEGIAS.clear()
        PerfilStrategyFactory._ESTRATEGIAS.update(original)


@pytest.mark.unit
def test_filtrar_dados_por_usuario_e_nao_mutacao():
    dados = _dados_normalizados_exemplo()

    res_none = data_access.filtrar_dados_por_usuario(dados, None)
    res_admin = data_access.filtrar_dados_por_usuario(dados, {"id": 1, "tipo": "admin"})
    assert len(res_none["empresas"]) == 2
    assert len(res_admin["admins"]) == 1
    assert res_admin["empresas"] is not dados["empresas"]

    res_chefe = data_access.filtrar_dados_por_usuario(
        dados, {"id": 100, "tipo": "chefe", "id_empresa": 1}
    )
    assert res_chefe["admins"].empty
    assert res_chefe["empresas"]["id"].tolist() == [1]
    assert res_chefe["projetos"]["id"].tolist() == [10, 11]
    assert res_chefe["membros"]["id"].tolist() == [100, 101]
    assert res_chefe["sprints"]["id"].tolist() == [1, 2]
    assert res_chefe["tarefas"]["id"].tolist() == [1000, 1001]
    assert sorted(res_chefe["clientes"]["id"].tolist()) == [200, 202]
    assert res_chefe["membro_projeto"]["id_projeto"].tolist() == [10]

    res_membro = data_access.filtrar_dados_por_usuario(
        dados, {"id": 101, "tipo": "membro", "id_empresa": 1}
    )
    assert res_membro["admins"].empty
    assert res_membro["empresas"]["id"].tolist() == [1]
    assert res_membro["projetos"]["id"].tolist() == [10]
    assert res_membro["sprints"]["id"].tolist() == [1]
    assert res_membro["tarefas"]["id"].tolist() == [1000]
    assert res_membro["membros"]["id"].tolist() == [101]
    assert res_membro["demanda"].empty
    assert res_membro["clientes"].empty

    res_cliente = data_access.filtrar_dados_por_usuario(
        dados, {"id": 200, "tipo": "cliente"}
    )
    assert res_cliente["admins"].empty
    assert res_cliente["empresas"]["id"].tolist() == [1]
    assert res_cliente["projetos"]["id"].tolist() == [10]
    assert res_cliente["sprints"]["id"].tolist() == [1]
    assert res_cliente["tarefas"]["id"].tolist() == [1000]
    assert res_cliente["clientes"]["id"].tolist() == [200]
    assert res_cliente["membros"].empty
    assert res_cliente["membro_projeto"].empty


@pytest.mark.unit
def test_escopo_usuario_por_perfil(monkeypatch):
    da_mock = _da_fake()
    monkeypatch.setattr(api, "da", da_mock)

    assert api._escopo_usuario(None, {"id": 1, "tipo": "admin"}) == {
        "company_ids": set(),
        "project_ids": set(),
        "task_ids": set(),
    }
    assert api._escopo_usuario(None, {"id": 100, "tipo": "chefe", "id_empresa": 1}) == {
        "company_ids": {1},
        "project_ids": {10, 11},
        "task_ids": set(),
    }
    assert api._escopo_usuario(None, {"id": 101, "tipo": "membro", "id_empresa": 1}) == {
        "company_ids": {1},
        "project_ids": {10},
        "task_ids": {1000},
    }
    assert api._escopo_usuario(None, {"id": 200, "tipo": "cliente"}) == {
        "company_ids": {1},
        "project_ids": {10},
        "task_ids": set(),
    }


@pytest.mark.unit
def test_verificar_usuario_existente_por_perfil(monkeypatch):
    da_mock = _da_fake()
    monkeypatch.setattr(api, "da", da_mock)

    assert api._verificar_usuario_existente(None, "admin", 1)["id"] == 1
    assert api._verificar_usuario_existente(None, "chefe", 101)["id"] == 101
    assert api._verificar_usuario_existente(None, "membro", 101)["id"] == 101
    assert api._verificar_usuario_existente(None, "cliente", 200)["id"] == 200

    for tipo, esperado in [
        ("admin", "Administrador 999 não encontrado."),
        ("chefe", "Membro 999 não encontrado."),
        ("membro", "Membro 999 não encontrado."),
        ("cliente", "Cliente 999 não encontrado."),
    ]:
        with pytest.raises(HTTPException) as exc_info:
            api._verificar_usuario_existente(None, tipo, 999)
        assert exc_info.value.status_code == 404
        assert exc_info.value.detail == esperado


@pytest.mark.unit
def test_auditoria_permissoes_e_filtros_de_estrategias():
    da_mock = _da_fake()
    dados = _dados_normalizados_exemplo()

    assert AdminStrategy().executar_auditoria(dados, da_mock) == [("check_geral", 0)]
    assert ChefeStrategy().executar_auditoria(dados, da_mock) == [("check_geral", 0)]
    assert MembroStrategy().executar_auditoria(dados, da_mock) == [("check_geral", 0)]
    assert ClienteStrategy().executar_auditoria(dados, da_mock) == [("check_cliente", 1)]

    membro_strat = MembroStrategy()
    with pytest.raises(AcessoNegadoPerfilError):
        membro_strat.validar_acesso_recurso("clientes")
    with pytest.raises(AcessoNegadoPerfilError):
        membro_strat.validar_acesso_recurso("clientes", detalhado=True)
    with pytest.raises(AcessoNegadoPerfilError):
        membro_strat.validar_acesso_recurso("demandas")
    membro_strat.validar_acesso_recurso("tarefas")

    cliente_strat = ClienteStrategy()
    with pytest.raises(AcessoNegadoPerfilError):
        cliente_strat.validar_acesso_recurso("membros")
    with pytest.raises(AcessoNegadoPerfilError):
        cliente_strat.validar_acesso_recurso("membros", detalhado=True)
    with pytest.raises(AcessoNegadoPerfilError):
        cliente_strat.validar_acesso_recurso("tarefas")
    cliente_strat.validar_acesso_recurso("clientes")

    chefe_user = {"id": 100, "tipo": "chefe", "id_empresa": 1}
    chefe_strat = ChefeStrategy()
    clientes_lista = [
        {"id": 200, "id_empresa": 1},
        {"id": 201, "id_empresa": 2},
        {"id": 202, "id_empresa": 2},
    ]
    assert [c["id"] for c in chefe_strat.filtrar_clientes(None, chefe_user, clientes_lista, da_mock)] == [200, 202]
    assert [
        m["id"]
        for m in chefe_strat.filtrar_membros(
            None, chefe_user, [{"id": 101, "id_empresa": 1}, {"id": 102, "id_empresa": 2}], da_mock
        )
    ] == [101]
    assert [
        t["id"]
        for t in chefe_strat.filtrar_tarefas(
            None, chefe_user, [{"id": 1000, "id_projeto": 10}, {"id": 1002, "id_projeto": 20}], da_mock
        )
    ] == [1000]
    assert [
        d["id_projeto"]
        for d in chefe_strat.filtrar_demandas(
            None, chefe_user, [{"id_projeto": 10, "id_cliente": 200}, {"id_projeto": 20, "id_cliente": 201}], da_mock
        )
    ] == [10]
    assert chefe_strat.pode_acessar_tarefa(None, chefe_user, {"id": 1000, "id_projeto": 10}, da_mock) is True
    assert chefe_strat.pode_acessar_tarefa(None, chefe_user, {"id": 1002, "id_projeto": 20}, da_mock) is False

    membro_user = {"id": 101, "tipo": "membro", "id_empresa": 1}
    assert [
        m["id"]
        for m in membro_strat.filtrar_membros(
            None, membro_user, [{"id": 100, "id_empresa": 1}, {"id": 101, "id_empresa": 1}], da_mock
        )
    ] == [101]
    assert [
        t["id"]
        for t in membro_strat.filtrar_tarefas(
            None, membro_user, [{"id": 1000, "id_projeto": 10}, {"id": 1001, "id_projeto": 11}], da_mock
        )
    ] == [1000]
    assert membro_strat.pode_acessar_tarefa(None, membro_user, {"id": 1000, "id_projeto": 10}, da_mock) is True
    assert membro_strat.pode_acessar_tarefa(None, membro_user, {"id": 1001, "id_projeto": 11}, da_mock) is False

    cliente_user = {"id": 200, "tipo": "cliente"}
    assert [c["id"] for c in cliente_strat.filtrar_clientes(None, cliente_user, clientes_lista, da_mock)] == [200]
    assert [
        d["id_cliente"]
        for d in cliente_strat.filtrar_demandas(
            None, cliente_user, [{"id_projeto": 10, "id_cliente": 200}, {"id_projeto": 20, "id_cliente": 201}], da_mock
        )
    ] == [200]
    assert [
        d["id_cliente"]
        for d in cliente_strat.filtrar_demandas_do_projeto(
            cliente_user, [{"id_projeto": 10, "id_cliente": 200}, {"id_projeto": 20, "id_cliente": 201}]
        )
    ] == [200]
    assert cliente_strat.pode_acessar_tarefa(None, cliente_user, {"id": 1000, "id_projeto": 10}, da_mock) is False


@pytest.mark.unit
def test_tabela_por_tipo_usuario():
    assert data_access._tabela_por_tipo_usuario("admin") == "admins"
    assert data_access._tabela_por_tipo_usuario("chefe") == "membros"
    assert data_access._tabela_por_tipo_usuario("membro") == "membros"
    assert data_access._tabela_por_tipo_usuario("cliente") == "clientes"
    assert data_access._tabela_por_tipo_usuario("inexistente") is None
