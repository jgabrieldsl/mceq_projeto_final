# Roteiro Cronometrado do Vídeo da Equipe (Máx. 10 Minutos)

**Disciplina:** MCEQ 12576 – Métodos de Computação Experimental e Quantitativa (PUC-Campinas – 2º Semestre de 2026)  
**Regras Críticas (Seção 7):**
- Duração máxima: **10:00 minutos** (sugestão abaixo fechando em **8:30 min**, com **1:30 min de folga** para transições);
- Publicar no **YouTube** como **"Não listado"** (nunca como "Privado");
- **Todos os 3 membros devem apresentar uma parte identificada** (dizer o nome ao começar sua fala);
- Colar o link definitivo do YouTube no `artigo_final_MCEQ.docx` (na Nota do Título da pág. 1 e na seção *Disponibilidade de Dados e Código* da pág. 4) e **testar o link em uma janela anônima** antes de exportar o PDF final.

---

## Divisão Equilibrada entre os 3 Integrantes

| Integrante | Blocos que apresenta | Tempo estimado |
| :--- | :--- | :---: |
| **1. João Gabriel da Silva Leite** | Bloco 1 (Problema, Adaptação do Protocolo e Hipóteses) + Bloco 2 (Parte A: Base Pública OSF e Proveniência) | ~2 min 45 s |
| **2. Yuri Cardoso Balieiro** | Bloco 2 (Parte B: Limpeza, Desenho em Blocos e Escolha do Teste) + Bloco 3 (Resultado Principal, Figura 1 e Decisão de Engenharia) | ~3 min 15 s |
| **3. Pedro de Mello Porto Daou** | Bloco 4 (Análises Exploratórias e as 4 Ameaças à Validade) + Bloco 5 (Conclusão, Reprodutibilidade e Próximos Passos) | ~2 min 30 s |

---

## Fala Passo a Passo (Pronta para Apresentar)

### BLOCO 1: Problema, Pergunta e Hipóteses (0:00 – 1:15) — *João Gabriel*
- **Na tela:** Slide ou topo do artigo mostrando Título, Autores e Seção 1 (Introdução) + Protocolo de 1 página.
- **Fala sugerida (João Gabriel):**
  > "Olá professores Wemerson e Leonardo, meu nome é **João Gabriel da Silva Leite**, e junto com o **Yuri Cardoso Balieiro** e o **Pedro de Mello Porto Daou** vou apresentar nosso projeto final sobre o envio de notificações push e a frequência diária de abertura de aplicativos móveis.
  >
  > Na Semana 4, nossa Ficha de Hipótese partiu do problema prático de alertas push de PIX recebido em aplicativos bancários. Na revisão da literatura da Semana 5, analisamos as revisões sistemáticas de Wohllebe (2020), Philip e Hidayaturrahman (2024) e Mehrotra e Musolesi (2020), que apontaram duas grandes lacunas: a maioria dos estudos usa questionários subjetivos em vez de telemetria real de abertura do app, e faltam comparações controladas entre regimes de envio.
  >
  > Como logs bancários reais de PIX são protegidos por sigilo comercial, aplicamos a regra da Seção 3.3 do roteiro e adaptamos nosso protocolo — antes de rodar qualquer teste — para uma base pública real de telemetria móvel na OSF, mantendo o mesmo mecanismo (notificação push) e a mesma variável de resposta (aberturas do app no mesmo dia).
  >
  > Nossa **pergunta de pesquisa (GQM)** é: *Em usuários de um aplicativo móvel com coleta longitudinal, o regime diário de entrega de notificações push (Entrega Baixa: 1–2, Moderada: 3 e Completa: 4 pushes/dia) está associado a diferenças no número médio de aberturas do aplicativo no mesmo dia?*
  >
  > Definimos a priori, com $\alpha = 0,05$:
  > - **$H_0: \mu_{\text{Baixa}} = \mu_{\text{Moderada}} = \mu_{\text{Completa}}$** (igualdade na média de aberturas diárias entre os três regimes);
  > - **$H_1: \exists\, i \neq j \text{ tal que } \mu_i \neq \mu_j$** (ao menos um regime difere dos demais)."

---

### BLOCO 2 (Parte A): Base Pública e Proveniência (1:15 – 2:45) — *João Gabriel*
- **Na tela:** Seção 3 do artigo (Método) + página da base na OSF (`https://osf.io/n4sgb/`) ou `README.md` do repositório.
- **Fala sugerida (João Gabriel):**
  > "Sobre a **base pública escolhida**: utilizamos o pacote de reprodutibilidade de Dvořák, Kreidl e Tancoš (2026), depositado com identificador persistente na Open Science Framework (`osf.io/n4sgb`), sob licença aberta para reprodução acadêmica.
  >
  > Os autores originais monitoraram **201 usuários** de smartphone Android durante 4 ondas de 14 dias, com até 4 janelas diárias de notificação push, totalizando **42.504 janelas** medidas automaticamente via API do Android com precisão de milissegundos.
  >
  > Como ninguém sorteou em quais dias o usuário receberia todas as 4 notificações ou apenas 1 a 3 (o que dependia de conectividade ou aparelho ligado), declaramos nosso estudo explicitamente como **observacional**, utilizando apenas linguagem de associação estatística e nunca de causalidade. Agora passo a palavra para o Yuri explicar a limpeza, o desenho em blocos e os resultados."

---

### BLOCO 2 (Parte B): Limpeza, Desenho em Blocos e Teste (2:45 – 4:15) — *Yuri Cardoso Balieiro*
- **Na tela:** Script `analise.py` e Tabela 1 do artigo.
- **Fala sugerida (Yuri):**
  > "Olá professores, meu nome é **Yuri Cardoso Balieiro**. Vou detalhar nossa limpeza reprodutível, o desenho experimental e o resultado principal.
  >
  > No nosso script `analise.py`, carregamos o arquivo bruto `notif_data_final.dta` sem nenhuma edição manual. Primeiro, removemos **3 janelas** (0,007% da base) marcadas no dicionário de variáveis dos autores com o código `-666`, que indica erro de gravação de timestamp.
  >
  > Em seguida, agregamos as 42.501 janelas válidas nos **10.626 usuários-dia**. Observamos que nos **3.123 dias** em que nenhuma notificação push foi entregue (0 pushes), houve **zero aberturas** em 100% dos casos — o que mostra que o usuário só abre o app quando estimulado pelo push, mas gera variância zero. Por isso, focamos nos **7.503 usuários-dia ativos** (de 1 a 4 pushes entregues).
  >
  > Como cada pessoa tem um hábito diferente de uso do celular (fator de perturbação conhecido), aplicamos o **Delineamento em Blocos Casualizados (DBC)** com **$k = 3$ regimes** visto na aula de 10/11: cada usuário (`p_id`) é um **bloco** avaliado nos três níveis — **Entrega Baixa (1–2 pushes/dia)**, **Entrega Moderada (3 pushes/dia)** e **Entrega Completa (4 pushes/dia)**. Dos 201 usuários, 41 não tinham observações nos três regimes simultaneamente, restando **$n = 160$ blocos completos** ($N = 480$ médias usuário-regime).
  >
  > Para escolher o teste, verificamos a normalidade dos $480$ resíduos do DBC com **Shapiro-Wilk**, obtendo $W = 0,9968$ e $p = 0,4590 > 0,05$. Como a normalidade foi atendida, aplicamos a **ANOVA em Blocos (DBC)** a $\alpha = 0,05$, complementada pelo teste não paramétrico de **Friedman** (com $W$ de Kendall) e por comparações pós-hoc pareadas com correção de **Holm-Bonferroni**."

---

### BLOCO 3: Resultado Principal e Decisão de Engenharia (4:15 – 6:00) — *Yuri Cardoso Balieiro*
- **Na tela:** Slides 6 e 7 (`Tabela 1` e **`Figura 1`** do artigo em destaque).
- **Fala sugerida (Yuri):**
  > "Olhando para a **Tabela 1** e para a **Figura 1**, que construímos seguindo os princípios de Cleveland (eixos começando estritamente em zero e exibindo a dispersão individual):
  >
  > - No Painel (a), vemos uma escada monotônica clara nos 160 blocos: sob **Entrega Baixa (1–2 pushes/dia)**, a média foi de **1,06 aberturas/dia** ($\text{DP} = 0,47$; mediana = $1,00$); sob **Entrega Moderada (3 pushes/dia)**, subiu para **1,95 aberturas/dia** ($\text{DP} = 0,81$; mediana = $2,04$); e sob **Entrega Completa (4 pushes/dia)**, atingiu **2,68 aberturas/dia** ($\text{DP} = 0,91$; mediana = $2,94$).
  > - A **ANOVA em Blocos (DBC)** resultou em $F(2, 318) = 451,05$ e **$p = 1,41 \times 10^{-93} < 0,05$**, rejeitando categoricamente $H_0$, com tamanho de efeito **$\eta^2_p = 0,739$** (73,9% da variância intrabloco explicada pelo regime). O **teste de Friedman** confirmou o resultado ($\chi^2 = 252,90$, $p = 1,21 \times 10^{-55}$, $W$ de Kendall = $0,790$).
  > - No Painel (b), vemos os **Intervalos de Confiança de 95%** do pós-hoc pareado (correção de Holm): **Moderada vs. Baixa** ($+0,89$ aberturas/dia, IC 95% $[0,78; 1,00]$, $d_z = 1,28$), **Completa vs. Moderada** ($+0,73$, IC 95% $[0,64; 0,81]$, $d_z = 1,29$) e **Completa vs. Baixa** ($+1,62$ aberturas/dia, IC 95% $[1,50; 1,74]$, $d_z = 2,10$).
  >
  > **Traduzindo para uma decisão de Engenharia de Software:** cada incremento no regime de entrega associa-se a ganhos substanciais de engajamento ($d_z > 1,20$), chegando a um aumento relativo de **+152,8%** entre a entrega baixa e a completa. Ou seja, falhas técnicas na entrega de push derrubam severamente o engajamento diário. Passo agora a palavra para o Pedro."

---

### BLOCO 4: Análises Exploratórias e Ameaças à Validade (6:00 – 7:30) — *Pedro de Mello Porto Daou*
- **Na tela:** Slide 8 (`Análises Exploratórias` e `Ameaças à Validade`).
- **Fala sugerida (Pedro):**
  > "Olá professores, meu nome é **Pedro de Mello Porto Daou**. Vou apresentar nossas análises exploratórias, as ameaças à validade e a conclusão.
  >
  > Seguindo as regras de integridade científica contra *p-hacking* e *HARKing*, separamos na Seção 4.2 três análises que não faziam parte da hipótese primária do protocolo:
  > 1. Primeiro, avaliamos o **contraste binário** (Completa 4 vs. Parcial 1–3) nos **$n = 194$ blocos pareados**, confirmando ganho médio de **$+1,11$ aberturas/dia** ($t = 24,44$; $p = 2,80 \times 10^{-61}$; $d_z = 1,75$; permutação com semente `2026`: $p < 0,0001$), e também no nível usuário-dia via Welch ($t = 40,17$; $A = 0,75$).
  > 2. Segundo, avaliamos a moderadora **dia da semana** nos dias com 4 pushes ($n = 190$ blocos): dias úteis tiveram média maior que finais de semana ($2,72$ vs. $2,45$ aberturas/dia; $t = 6,28$; $p = 1,11 \times 10^{-9}$; $d_z = 0,46$).
  > 3. Terceiro, avaliamos o **estado da tela do celular no minuto anterior ao disparo** ($n = 198$ blocos): quando a notificação chegou com a tela ligada, a taxa média de abertura foi de **76,9%** contra **61,2%** com a tela desligada ($+15,7$ pontos percentuais; $t = 13,39$; $p = 8,41 \times 10^{-30}$; $d_z = 0,95$).
  >
  > Na **Seção 5**, discutimos os quatro tipos de **ameaças à validade** (Wohlin et al., 2012):
  > - **Conclusão:** mitigamos testando a normalidade dos resíduos do DBC (Shapiro-Wilk, $p = 0,4590$), confirmando com Friedman, aplicando correção de Holm no pós-hoc e relatando todas as exclusões (3 janelas `-666` e 41 blocos incompletos).
  > - **Interna:** como é um estudo observacional sem sorteio, fatores de confusão (como o usuário estar com o celular desligado ou bateria baixa em dias mais ocupados) impedem conclusões causais. Mitigamos a variação entre indivíduos com a blocagem por usuário e mantendo linguagem associativa.
  > - **Construto:** receber mais notificações oferece mais oportunidades mecânicas de abrir o app; mitigamos isso avaliando também a taxa percentual de abertura por notificação na análise da tela ativa.
  > - **Externa:** a base vem de adolescentes tchecos em um app de questionários (EMA), o que impede generalizar diretamente para usuários adultos de apps bancários e alertas de PIX sem um estudo específico no setor financeiro."

---

### BLOCO 5: Conclusão e Reprodutibilidade (7:30 – 8:30) — *Pedro de Mello Porto Daou*
- **Na tela:** Slide 9 (`Conclusão`, `Teste A/B` e `GitHub`).
- **Fala sugerida (Pedro):**
  > "Concluindo nosso trabalho: respondemos à pergunta de pesquisa demonstrando que o regime diário de entrega de notificações push está fortemente associado ao número de aberturas no mesmo dia ($F(2, 318) = 451,05$; $\eta^2_p = 0,739$), exibindo relação dose-resposta crescente de **1,06** (Baixa) para **1,95** (Moderada) e **2,68 aberturas/dia** (Completa), e que disparar notificações quando a tela está ativa eleva a conversão em $15,7$ pontos percentuais.
  >
  > Como **próximo passo** para transformar estes resultados preliminares em um estudo completo no domínio bancário, propomos realizar um experimento controlado aleatorizado (teste A/B) em um protótipo de carteira digital, sorteando o envio imediato versus agrupado de alertas PIX.
  >
  > Todo o nosso código Python (`analise.py`), o arquivo `requirements.txt`, o `README.md` passo a passo e os dados limpos estão disponíveis no repositório cujo link consta no artigo, permitindo reproduzir todos os números e a Figura 1 com um único comando. Muito obrigado!"
