#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MCEQ 12576 - Projeto Final (PUC-Campinas - 2º Semestre de 2026)
Script Reprodutível: Do Dado Bruto aos Números e Figuras do Artigo

Integrantes:
- João Gabriel da Silva Leite (RA: 24787392)
- Yuri Cardoso Balieiro (RA: 24011525)
- Pedro de Mello Porto Daou (RA: 21010698)

Base Pública Utilizada:
Dvořák, D.; Kreidl, M.; Tancoš, M. (2026). Effects of Questionnaire Notifications
on Engagement and Attrition in an Ecological Momentary Assessment Study:
Longitudinal Observational Study. Open Science Framework (OSF), ID: n4sgb.
URL: https://osf.io/n4sgb/ | Arquivo bruto: notif_data_final.dta
"""

import os
import urllib.request
import numpy as np
import pandas as pd
import pyreadstat
from scipy import stats
from statsmodels.stats.multitest import multipletests
import matplotlib.pyplot as plt

# Semente fixa conforme recomendação da Seção 8 do roteiro (default_rng(2026))
RNG = np.random.default_rng(2026)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
RAW_DIR = os.path.join(BASE_DIR, "dados", "brutos")
CLEAN_DIR = os.path.join(BASE_DIR, "dados", "limpos")
FIG_DIR = os.path.join(BASE_DIR, "figuras")

os.makedirs(RAW_DIR, exist_ok=True)
os.makedirs(CLEAN_DIR, exist_ok=True)
os.makedirs(FIG_DIR, exist_ok=True)

RAW_FILE = os.path.join(RAW_DIR, "notif_data_final.dta")
OSF_DOWNLOAD_URL = "https://osf.io/download/h3u62/"


def baixar_dados_brutos():
    """Baixa o arquivo bruto notif_data_final.dta da OSF caso não exista localmente."""
    if not os.path.exists(RAW_FILE):
        print(f"[1/4] Baixando dados brutos de {OSF_DOWNLOAD_URL} ...")
        urllib.request.urlretrieve(OSF_DOWNLOAD_URL, RAW_FILE)
        print(f"      Salvo em: {RAW_FILE}")
    else:
        print(f"[1/4] Arquivo bruto já presente em: {RAW_FILE}")


def limpar_e_agregar_dados():
    """
    Carrega os dados brutos (42.504 janelas de 201 usuários), aplica as regras
    transparentes de limpeza documentadas no Codebook (Multimedia Appendix 9)
    e produz as bases limpas em dados/limpos/.
    """
    print("[2/4] Carregando e limpando dados brutos...")
    df, _ = pyreadstat.read_dta(RAW_FILE)
    n_total_janelas = len(df)
    n_usuarios_total = df["p_id"].nunique()

    # 1. Identificar registros com erro de sistema documentado no Codebook (-666 em opened)
    mask_erro_666 = df["opened"] == "-666"
    n_erro_666 = int(mask_erro_666.sum())

    # Remove as 3 janelas com erro de registro (-666) antes da agregação
    df_valido = df[~mask_erro_666].copy()

    # Variável binária de abertura do aplicativo na janela (1 = aberto, 0 = não aberto)
    df_valido["is_opened"] = (df_valido["opened_bin"] == "1").astype(int)

    # Número de notificações (inicial + lembretes) enviadas na janela
    df_valido["notification_count_num"] = pd.to_numeric(
        df_valido["notification_count"].replace("NA", np.nan), errors="coerce"
    ).fillna(0)

    # Tempo de tela ligada no minuto anterior à 1ª notificação (segundos, vírgula -> ponto)
    df_valido["on_1_min_num"] = pd.to_numeric(
        df_valido["on_1_min"].str.replace(",", ".").replace("NA", np.nan),
        errors="coerce",
    )
    df_valido["screen_on"] = np.where(
        df_valido["on_1_min_num"].isna(), np.nan, (df_valido["on_1_min_num"] > 0).astype(int)
    )

    # Agregação por usuário-dia (p_id, burst, day_in_study)
    daily = df_valido.groupby(["p_id", "burst", "day_in_study"], as_index=False).agg(
        janelas_validas=("questionnaire", "count"),
        notified_windows=("notified_bin", "sum"),
        total_pushes=("notification_count_num", "sum"),
        daily_opens=("is_opened", "sum"),
        is_weekend=("is_weekend", "first"),
    )
    n_user_days_total = len(daily)

    # Dias inativos (notified_windows == 0: aplicativo não entregou nenhuma notificação no dia)
    n_dias_sem_notificacao = int((daily["notified_windows"] == 0).sum())

    # Dias ativos (ao menos 1 notificação push entregue no dia: notified_windows de 1 a 4)
    daily_active = daily[daily["notified_windows"] >= 1].copy()
    daily_active["regime_push"] = np.where(
        daily_active["notified_windows"] == 4,
        "Completa (4 pushes/dia)",
        "Parcial (1-3 pushes/dia)",
    )
    daily_active["regime_3"] = np.select(
        [
            daily_active["notified_windows"] <= 2,
            daily_active["notified_windows"] == 3,
            daily_active["notified_windows"] == 4,
        ],
        [
            "Baixa (1-2 pushes/dia)",
            "Moderada (3 pushes/dia)",
            "Completa (4 pushes/dia)",
        ],
        default="",
    )

    # Salva tabela limpa de usuário-dia ativo
    caminho_daily_csv = os.path.join(CLEAN_DIR, "dados_limpos_usuario_dia.csv")
    daily_active.to_csv(caminho_daily_csv, index=False)

    # Agregação em Blocos para k = 3 Tratamentos (Nível do Usuário p_id = Bloco)
    user_pivot_3 = (
        daily_active.groupby(["p_id", "regime_3"])["daily_opens"]
        .mean()
        .unstack()
    )
    cols_3 = ["Baixa (1-2 pushes/dia)", "Moderada (3 pushes/dia)", "Completa (4 pushes/dia)"]
    user_paired_3 = user_pivot_3.dropna(subset=cols_3)[cols_3].copy()
    caminho_paired3_csv = os.path.join(CLEAN_DIR, "dados_limpos_pareados_3grupos.csv")
    user_paired_3.reset_index().to_csv(caminho_paired3_csv, index=False)

    # Agregação em Blocos para 2 Regimes (Completa vs. Parcial 1-3)
    user_Pivot = (
        daily_active.groupby(["p_id", "regime_push"])["daily_opens"]
        .mean()
        .unstack()
    )
    user_paired = user_Pivot.dropna(
        subset=["Completa (4 pushes/dia)", "Parcial (1-3 pushes/dia)"]
    ).copy()
    user_paired["dif_completa_menos_parcial"] = (
        user_paired["Completa (4 pushes/dia)"] - user_paired["Parcial (1-3 pushes/dia)"]
    )
    n_excluidos_bloco_incompleto = n_usuarios_total - len(user_paired)

    caminho_paired_csv = os.path.join(CLEAN_DIR, "dados_limpos_pareados_usuario.csv")
    user_paired.reset_index().to_csv(caminho_paired_csv, index=False)

    print(f"      Total de janelas brutas: {n_total_janelas} ({n_usuarios_total} usuários)")
    print(f"      Janelas excluídas por erro de log (-666): {n_erro_666}")
    print(f"      Total de usuários-dia: {n_user_days_total}")
    print(f"      Usuários-dia sem notificação (0 pushes -> 0 aberturas): {n_dias_sem_notificacao}")
    print(f"      Usuários-dia ativos (1 a 4 pushes): {len(daily_active)}")
    print(f"      Usuários com blocos completos (k=3 grupos: Baixa/Moderada/Completa): {len(user_paired_3)}")
    print(f"      Usuários com blocos completos (2 regimes: Completa/Parcial): {len(user_paired)} (excluídos: {n_excluidos_bloco_incompleto})")

    return df_valido, daily, daily_active, user_paired, user_paired_3


def estatistica_descritiva_grupo(vetor):
    """Retorna dicionário com n, média, DP, mediana, Q1, Q3, IQR, CV% e skewness."""
    v = np.asarray(vetor, dtype=float)
    q1, med, q3 = np.percentile(v, [25, 50, 75])
    iqr = q3 - q1
    media = np.mean(v)
    dp = np.std(v, ddof=1)
    cv = (dp / media) * 100.0 if media != 0 else np.nan
    skew = stats.skew(v, bias=False)
    lim_inf = q1 - 1.5 * iqr
    lim_sup = q3 + 1.5 * iqr
    n_outliers = int(((v < lim_inf) | (v > lim_sup)).sum())
    return {
        "n": len(v),
        "media": media,
        "dp": dp,
        "mediana": med,
        "q1": q1,
        "q3": q3,
        "iqr": iqr,
        "cv_pct": cv,
        "skew": skew,
        "n_outliers": n_outliers,
    }


def r_bisserial_wilcoxon(x, y):
    """Calcula a correlação posto-bisserial r para o teste de Wilcoxon pareado (Aula 08, slide 54)."""
    d = np.asarray(x) - np.asarray(y)
    r = stats.rankdata(np.abs(d))
    zeros = r[d == 0].sum() / 2.0
    mais = r[d > 0].sum() + zeros
    menos = r[d < 0].sum() + zeros
    return (mais - menos) / (mais + menos)


def executar_analises(df_valido, daily, daily_active, user_paired, user_paired_3):
    """Executa a análise confirmatória (DBC k=3 grupos, n=160 blocos) e as análises exploratórias."""
    print("\n[3/4] Executando testes estatísticos (Confirmatório DBC k=3 e Exploratórios)...")

    b_u = user_paired_3["Baixa (1-2 pushes/dia)"].values
    m_u = user_paired_3["Moderada (3 pushes/dia)"].values
    c3_u = user_paired_3["Completa (4 pushes/dia)"].values

    desc_b = estatistica_descritiva_grupo(b_u)
    desc_m = estatistica_descritiva_grupo(m_u)
    desc_c3 = estatistica_descritiva_grupo(c3_u)

    print("\n--- ESTATÍSTICA DESCRITIVA (CONFIRMATÓRIA DBC k=3, n = 160 blocos completos) ---")
    for nome, d in [
        ("Entrega Baixa (1-2 pushes/dia)", desc_b),
        ("Entrega Moderada (3 pushes/dia)", desc_m),
        ("Entrega Completa (4 pushes/dia)", desc_c3),
    ]:
        print(
            f"{nome:36s}: n={d['n']}, Média={d['media']:.2f}, DP={d['dp']:.2f}, "
            f"Mediana={d['mediana']:.2f}, IQR={d['iqr']:.2f} (Q1={d['q1']:.2f}, Q3={d['q3']:.2f}), "
            f"CV={d['cv_pct']:.1f}%, Assimetria(g1)={d['skew']:.2f}, Outliers(IQR)={d['n_outliers']}"
        )

    # DBC (ANOVA de 1 fator em blocos casualizados: y_ij = mu + tau_i + beta_j + eps_ij)
    Y = np.column_stack([b_u, m_u, c3_u])  # shape (n_blocos=160, k=3)
    n_b, k_t = Y.shape
    grand_mean = Y.mean()
    treat_means = Y.mean(axis=0)
    block_means = Y.mean(axis=1)

    ss_trat = n_b * np.sum((treat_means - grand_mean) ** 2)
    ss_bloco = k_t * np.sum((block_means - grand_mean) ** 2)
    ss_total = np.sum((Y - grand_mean) ** 2)
    ss_res = ss_total - ss_trat - ss_bloco

    df_trat = k_t - 1
    df_bloco = n_b - 1
    df_res = (n_b - 1) * (k_t - 1)

    ms_trat = ss_trat / df_trat
    ms_bloco = ss_bloco / df_bloco
    ms_res = ss_res / df_res

    f_trat = ms_trat / ms_res
    p_dbc = stats.f.sf(f_trat, df_trat, df_res)
    eta2_p = ss_trat / (ss_trat + ss_res)

    # Resíduos do DBC e verificação de normalidade (Shapiro-Wilk)
    fitted = treat_means[None, :] + block_means[:, None] - grand_mean
    residuos = (Y - fitted).ravel()
    shapiro_dbc = stats.shapiro(residuos)

    # Teste Alternativo Não Paramétrico para DBC: Teste de Friedman + W de Kendall
    chi2_friedman, p_friedman = stats.friedmanchisquare(b_u, m_u, c3_u)
    w_kendall = chi2_friedman / (n_b * (k_t - 1))

    print("\n--- RESULTADO DO TESTE CONFIRMATÓRIO (DBC k=3 GRUPOS, n=160 BLOCOS) ---")
    print(f"ANOVA em Blocos (DBC): F({df_trat}, {df_res}) = {f_trat:.2f}, p = {p_dbc:.4e}, eta2_parcial = {eta2_p:.3f}")
    print(f"Normalidade dos resíduos do DBC (Shapiro-Wilk, N={len(residuos)}): W = {shapiro_dbc.statistic:.4f}, p = {shapiro_dbc.pvalue:.4f}")
    print(f"Teste de Friedman (não paramétrico): chi2 = {chi2_friedman:.2f}, gl = {k_t-1}, p = {p_friedman:.4e}, W_Kendall = {w_kendall:.3f}")

    # Pós-hoc pareado com correção de Holm-Bonferroni (3 pares)
    pares = [
        ("Moderada (3) - Baixa (1-2)", m_u, b_u),
        ("Completa (4) - Moderada (3)", c3_u, m_u),
        ("Completa (4) - Baixa (1-2)", c3_u, b_u),
    ]
    raw_pvals = []
    res_pares = []
    for nome_par, x_hi, x_lo in pares:
        d_par = x_hi - x_lo
        t_res = stats.ttest_rel(x_hi, x_lo)
        ic_res = t_res.confidence_interval(0.95)
        w_res = stats.wilcoxon(x_hi, x_lo)
        dz_val = np.mean(d_par) / np.std(d_par, ddof=1)
        raw_pvals.append(t_res.pvalue)
        res_pares.append({
            "par": nome_par,
            "media_dif": np.mean(d_par),
            "dp_dif": np.std(d_par, ddof=1),
            "t": t_res.statistic,
            "gl": t_res.df,
            "p_raw": t_res.pvalue,
            "ic_low": ic_res.low,
            "ic_high": ic_res.high,
            "dz": dz_val,
            "p_wilcoxon": w_res.pvalue,
        })

    # Correção de Holm
    order = np.argsort(raw_pvals)
    m_tests = len(raw_pvals)
    for rank_idx, orig_idx in enumerate(order):
        adj = min(1.0, raw_pvals[orig_idx] * (m_tests - rank_idx))
        if rank_idx > 0:
            prev_adj = res_pares[order[rank_idx - 1]]["p_holm"]
            adj = max(adj, prev_adj)
        res_pares[orig_idx]["p_holm"] = adj

    print("\n--- PÓS-HOC PAREADO (CORREÇÃO DE HOLM) ---")
    for rp in res_pares:
        print(
            f"{rp['par']:28s}: dif={rp['media_dif']:+.2f} (DP={rp['dp_dif']:.2f}), "
            f"IC95%=[{rp['ic_low']:.2f}; {rp['ic_high']:.2f}], t={rp['t']:.2f}, "
            f"p_Holm={rp['p_holm']:.4e}, dz={rp['dz']:.2f}, p_Wilcoxon={rp['p_wilcoxon']:.4e}"
        )

    # Comparação Binária Complementar (2 regimes: Completa 4 vs. Parcial 1-3, n = 194)
    c_u = user_paired["Completa (4 pushes/dia)"].values
    p_u = user_paired["Parcial (1-3 pushes/dia)"].values
    d_u = user_paired["dif_completa_menos_parcial"].values
    desc_comp = estatistica_descritiva_grupo(c_u)
    desc_parc = estatistica_descritiva_grupo(p_u)
    desc_dif = estatistica_descritiva_grupo(d_u)
    shapiro_res = stats.shapiro(d_u)
    t_par = stats.ttest_rel(c_u, p_u, alternative="greater")
    ic_par = stats.ttest_rel(c_u, p_u).confidence_interval(0.95)
    d_z = desc_dif["media"] / desc_dif["dp"]
    w_par = stats.wilcoxon(c_u, p_u, alternative="greater")
    r_rb = r_bisserial_wilcoxon(c_u, p_u)
    sinais = RNG.choice([-1, 1], size=(10000, len(d_u)))
    p_perm = np.mean((sinais * d_u).mean(axis=1) >= desc_dif["media"])

    print("\n--- ANÁLISE COMPLEMENTAR BINÁRIA (2 REGIMES, n=194 BLOCOS) ---")
    print(f"Shapiro-Wilk d_i: W={shapiro_res.statistic:.4f}, p={shapiro_res.pvalue:.4f}")
    print(f"Completa={desc_comp['media']:.2f} vs Parcial={desc_parc['media']:.2f} | dif=+{desc_dif['media']:.2f}, "
          f"t={t_par.statistic:.2f}, gl={t_par.df}, p={t_par.pvalue:.4e}, IC95%=[{ic_par.low:.2f}; {ic_par.high:.2f}], dz={d_z:.2f}, "
          f"Wilcoxon r_rb={r_rb:.3f}, p_perm={p_perm:.4f}")

    # =========================================================================
    # ANÁLISES EXPLORATÓRIAS (Declaradas em subseção própria conforme Seção 9)
    # =========================================================================
    print("\n--- ANÁLISES EXPLORATÓRIAS ---")

    # Exploratória 1: Comparação não-pareada no nível de usuário-dia (n = 5168 vs n = 2335) via Welch e Mann-Whitney
    g_comp_day = daily_active[daily_active["notified_windows"] == 4]["daily_opens"].values
    g_parc_day = daily_active[daily_active["notified_windows"] < 4]["daily_opens"].values
    t_welch = stats.ttest_ind(g_comp_day, g_parc_day, equal_var=False, alternative="greater")
    ic_welch = stats.ttest_ind(g_comp_day, g_parc_day, equal_var=False).confidence_interval(0.95)
    mw_day = stats.mannwhitneyu(g_comp_day, g_parc_day, alternative="greater")
    n1, n2 = len(g_comp_day), len(g_parc_day)
    sp_day = np.sqrt(((n1 - 1) * np.var(g_comp_day, ddof=1) + (n2 - 1) * np.var(g_parc_day, ddof=1)) / (n1 + n2 - 2))
    d_day = (np.mean(g_comp_day) - np.mean(g_parc_day)) / sp_day
    a_vd = mw_day.statistic / (n1 * n2)
    print(
        f"Exploratória 1 (Nível Usuário-Dia Independente, n1={n1}, n2={n2}): "
        f"Média Completa={np.mean(g_comp_day):.2f} (DP={np.std(g_comp_day, ddof=1):.2f}), "
        f"Média Parcial={np.mean(g_parc_day):.2f} (DP={np.std(g_parc_day, ddof=1):.2f}) | "
        f"Welch t={t_welch.statistic:.2f}, gl={t_welch.df:.1f}, p={t_welch.pvalue:.4e}, "
        f"IC95%=[{ic_welch.low:.2f}; {ic_welch.high:.2f}], d={d_day:.2f} | "
        f"Mann-Whitney A={a_vd:.2f}"
    )

    # Exploratória 2: Efeito moderador do período/contexto (Dias Úteis vs. Finais de Semana em dias com 4 notificações)
    daily4 = daily_active[daily_active["notified_windows"] == 4]
    u_wk = daily4.groupby(["p_id", "is_weekend"])["daily_opens"].mean().unstack().dropna()
    wk_util = u_wk[0].values
    wk_fds = u_wk[1].values
    t_wk = stats.ttest_rel(wk_util, wk_fds, alternative="greater")
    ic_wk = stats.ttest_rel(wk_util, wk_fds).confidence_interval(0.95)
    dz_wk = np.mean(wk_util - wk_fds) / np.std(wk_util - wk_fds, ddof=1)
    print(
        f"Exploratória 2 (Moderadora Dia Útil vs. Fim de Semana, n={len(u_wk)} usuários pareados): "
        f"Média Útil={np.mean(wk_util):.2f} (DP={np.std(wk_util, ddof=1):.2f}) vs. "
        f"Fim de Semana={np.mean(wk_fds):.2f} (DP={np.std(wk_fds, ddof=1):.2f}) | "
        f"t pareado={t_wk.statistic:.2f}, gl={t_wk.df}, p={t_wk.pvalue:.4e}, "
        f"IC95%=[{ic_wk.low:.2f}; {ic_wk.high:.2f}], dz={dz_wk:.2f}"
    )

    # Exploratória 3: Efeito do contexto imediato do smartphone (Tela Ligada vs. Desligada no minuto anterior ao push)
    df_notif = df_valido[df_valido["notified_bin"] == 1].dropna(subset=["screen_on"])
    u_scr = df_notif.groupby(["p_id", "screen_on"])["is_opened"].mean().unstack().dropna()
    scr_on = u_scr[1.0].values * 100.0
    scr_off = u_scr[0.0].values * 100.0
    t_scr = stats.ttest_rel(scr_on, scr_off, alternative="greater")
    ic_scr = stats.ttest_rel(scr_on, scr_off).confidence_interval(0.95)
    dz_scr = np.mean(scr_on - scr_off) / np.std(scr_on - scr_off, ddof=1)
    print(
        f"Exploratória 3 (Moderadora Tela Ligada vs. Desligada no disparo, n={len(u_scr)} usuários pareados): "
        f"Taxa abertura Tela Ligada={np.mean(scr_on):.1f}% (DP={np.std(scr_on, ddof=1):.1f}%) vs. "
        f"Tela Desligada={np.mean(scr_off):.1f}% (DP={np.std(scr_off, ddof=1):.1f}%) | "
        f"t pareado={t_scr.statistic:.2f}, gl={t_scr.df}, p={t_scr.pvalue:.4e}, "
        f"IC95%=[{ic_scr.low:.1f}; {ic_scr.high:.1f}] p.p., dz={dz_scr:.2f}"
    )

    return {
        "b_u": b_u,
        "m_u": m_u,
        "c3_u": c3_u,
        "res_pares": res_pares,
        "c_u": c_u,
        "p_u": p_u,
        "d_u": d_u,
        "desc_comp": desc_comp,
        "desc_parc": desc_parc,
        "desc_dif": desc_dif,
    }


def gerar_figura_artigo(resultados):
    """
    Gera a Figura 1 seguindo todos os princípios de Cleveland (1994) e da Aula 04:
    - 2D limpo, sem chartjunk;
    - Eixo de contagem/frequência começando estritamente em zero (0);
    - Painel (a): Boxplot + pontos individuais dos 3 grupos (Baixa 1-2, Moderada 3, Completa 4) nos 160 blocos;
    - Painel (b): Intervalos de confiança 95% pós-hoc pareados (com linha H0 = 0).
    """
    print("\n[4/4] Gerando Figura 1 para o artigo...")
    b_u = resultados["b_u"]
    m_u = resultados["m_u"]
    c3_u = resultados["c3_u"]
    res_pares = resultados["res_pares"]

    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.size": 8.5,
        "axes.titlesize": 9.0,
        "axes.labelsize": 8.5,
        "xtick.labelsize": 8.0,
        "ytick.labelsize": 8.0,
    })

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(3.45, 4.15), dpi=300, gridspec_kw={"height_ratios": [1.3, 1.05], "hspace": 0.50})

    # Painel (a): Boxplot comparativo dos 3 regimes com dispersão individual (eixo Y iniciando em 0)
    dados_grupos = [b_u, m_u, c3_u]
    labels_grupos = ["Baixa\n(1–2/dia)", "Moderada\n(3/dia)", "Completa\n(4/dia)"]
    cores = ["#c6dbef", "#6baed6", "#2171b5"]

    bp = ax1.boxplot(
        dados_grupos,
        tick_labels=labels_grupos,
        widths=0.42,
        patch_artist=True,
        showmeans=True,
        meanprops={"marker": "D", "markerfacecolor": "#d95f02", "markeredgecolor": "black", "markersize": 4.5},
        medianprops={"color": "#08306b", "linewidth": 1.6},
        boxprops={"edgecolor": "#08306b", "linewidth": 0.9},
        whiskerprops={"color": "#08306b", "linewidth": 0.9},
        capprops={"color": "#08306b", "linewidth": 0.9},
    )
    for patch, cor in zip(bp["boxes"], cores):
        patch.set_facecolor(cor)
        patch.set_alpha(0.78)

    for idx, valores in enumerate(dados_grupos, start=1):
        jitter = RNG.uniform(-0.10, 0.10, size=len(valores))
        ax1.scatter(
            np.full_like(valores, idx) + jitter,
            valores,
            color="#08306b",
            alpha=0.22,
            s=8,
            zorder=3,
        )

    ax1.set_ylim(0, 4.35)
    ax1.set_ylabel("Aberturas/dia", fontsize=8.0)
    ax1.set_title("(a) Aberturas diárias por regime (n = 160 blocos)", fontsize=8.5, pad=6)
    ax1.grid(axis="y", linestyle="--", alpha=0.4)
    ax1.plot([], [], "D", color="#d95f02", markeredgecolor="black", markersize=4.5, label="Média")
    ax1.plot([], [], "-", color="#08306b", linewidth=1.6, label="Mediana (Q2)")
    ax1.legend(loc="lower right", frameon=True, fontsize=7.2)

    # Painel (b): Gráfico de floresta / IC 95% das diferenças pareadas pós-hoc (eixo X iniciando em 0)
    y_pos = np.arange(len(res_pares))
    medias = [rp["media_dif"] for rp in res_pares]
    err_low = [rp["media_dif"] - rp["ic_low"] for rp in res_pares]
    err_high = [rp["ic_high"] - rp["media_dif"] for rp in res_pares]
    labels_pares = ["Mod. − Baixa", "Comp. − Mod.", "Comp. − Baixa"]

    ax2.axvline(0, color="#636363", linestyle=":", linewidth=1.3, label=r"$H_0$: dif. = 0")
    ax2.errorbar(
        medias,
        y_pos,
        xerr=[err_low, err_high],
        fmt="o",
        color="#d95f02",
        ecolor="#08306b",
        elinewidth=1.8,
        capsize=4,
        markersize=5.2,
        zorder=4,
    )
    for yp, md, rp in zip(y_pos, medias, res_pares):
        ax2.text(
            max(0.08, md - 0.15) if yp == 2 else md,
            yp + 0.20,
            f"+{md:.2f} [{rp['ic_low']:.2f}; {rp['ic_high']:.2f}] (dz={rp['dz']:.2f})",
            ha="left" if yp < 2 else "center",
            va="bottom",
            fontsize=6.8,
            color="#111315",
            fontweight="bold",
        )

    ax2.set_yticks(y_pos)
    ax2.set_yticklabels(labels_pares, fontsize=7.8)
    ax2.set_ylim(-0.5, 2.85)
    ax2.set_xlim(0, 2.25)
    ax2.set_xlabel("Diferença pareada e IC 95% (aberturas/dia)", fontsize=8.0)
    ax2.set_title("(b) Comparações pós-hoc pareadas (Holm)", fontsize=8.5, pad=6)
    ax2.grid(axis="x", linestyle="--", alpha=0.4)
    ax2.legend(loc="lower right", frameon=True, fontsize=7.2)

    fig_path = os.path.join(FIG_DIR, "figura1_resultados.png")
    plt.savefig(fig_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"      Figura salva com sucesso em: {fig_path}")


if __name__ == "__main__":
    baixar_dados_brutos()
    df_val, daily_all, daily_act, u_paired, u_paired_3 = limpar_e_agregar_dados()
    res = executar_analises(df_val, daily_all, daily_act, u_paired, u_paired_3)
    gerar_figura_artigo(res)
    print("\nPipeline concluído com sucesso! Todos os números e figuras foram gerados de forma reprodutível.")
