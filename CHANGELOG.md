# Changelog — ORLA

Formato inspirado em [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/). Datas no formato DD-MM-AAAA.
Nenhuma versão foi ainda construída nem ensaiada em hardware.

## [P02.3 CARAVELA rev. B — balão da caravela-portuguesa] — 26-12-2026

Pedido: foto da *Physalia* ("o corpo deveria ter uma forma mais caravela"), gravura da *Rhizostoma* e "melhorar o
design para inspiração na caravela portuguesa alforreca". Decisão em [ADR-P02-14](p02/docs/adr/ADR-P02-14-caravela-balao.md).

### Alterado
- O corpo à vista passa a ser um **balão comprido** (410 × 216 mm) assente na água, com 24 mm submersos: proa
  afilada e baixa, popa romba e alta. Impresso em 2 metades leves que se colam à volta do casco; a tampa fica
  embutida num poço do balão (`FLOAT` em `caravela_params.py`, `balao()` em `caravela.py`).
- **Crista contínua** de ponta a ponta em 3 peças, com orla franzida; alta à popa e no mastro, baixa sobre os
  laminados (`CREST`).
- Casco estanque todo laranja, com **8 nervuras** verticais abaixo da água (`RIBS`); 2 olhos de proa.
- Bolbo avançado 22 mm (era 18). Nova libré de referência "Physalia" (azul e magenta).
- Hidrostática: massa das metades do balão (pele + giroide [H]), silhueta ao vento a partir do CAD triangulado,
  sombra da crista nos laminados (§6 de `caravela_hidro.md`).
- Pacote de impressão: 20 peças, 9 placas, montagem do balão; página de lançamento com a 4.ª libré e as peças novas.
- Riscos R-P02.3-08..11, ensaios E-P02.3-10..11.

### Resultados [C] (rev. A → rev. B)
- Deslocamento 6,64 → 7,74 kg; lastro 3,11 → 3,31 kg; **GM 169 → 173 mm**; GZ máximo 247 → 254 mm a 120°;
  autorrecuperação de 5° a 175° nos dois eixos; caimento nulo.
- Área ao vento só corpo 197 → 425 cm² (P02.1: 144); força a 8 m/s ≈ 1,84 N (P02.1: 0,56 N). Energia de manutenção
  de posição **não recalculada**.
- Sombra da crista nos laminados, sol a 30°: 19 → 23 %.
- Peças impressas 16 → 20, 1,99 → 2,90 kg de ASA.

## [P02.3 CARAVELA — casco curvo, branco e laranja] — 21-12-2026

Pedido: inspiração na caravela portuguesa (mistura de inspiração e tecnologia), um corpo menos quadrado e o branco e
o laranja como cores predominantes. Leitura adotada: a **caravela-portuguesa** (*Physalia*, o balão com crista) e a
**caravela** dos Descobrimentos (vela latina, proa fina). O P02.2 GYRINUS fica intacto como alternativa.

### Acrescentado
- `p02_3/`: novo projeto, com o pipeline do P02.2 (CAD build123d, hidrostática, renders, prancha, impressão, pitch).
- Casco em ovo: planta em gota (proa em meia-elipse de 100 mm, popa em meio círculo de 80 mm) e perfil que estreita
  para baixo (80 % no fundo) e enche até 108 % à linha de água (`HULL`/`hull_scale` em `caravela_params.py`);
  junta sobreposta colada a meia altura.
- Tampa almofadada com **crista** laranja que sobe da proa até ao mastro e separa os dois laminados solares; marcação
  ORLA gravada nas faces planas da crista.
- Bandeira em **vela latina** (140 × 100 mm), condutas redondas, gaiola de postes cilíndricos, bolbo em torpedo
  (Ø64 mm) deslocado 18 mm para a frente para anular o caimento.
- Libré de referência **"Caravela"** (branco e laranja de sinal); "Sinal" (amarelo e preto) e "Grafite" ficam como
  alternativas.
- Documento `p02_3/docs/P02.3-caravela-design.md` (riscos R-P02.3-01..07, ensaios E-P02.3-01..09),
  [ADR-P02-13](p02/docs/adr/ADR-P02-13-caravela.md), página de lançamento `p02_3/pitch/`.

### Resultados [C] (P02.1 → P02.2 rev. B → P02.3)
- Deslocamento 6,02 → 6,72 → 6,64 kg; lastro 3,11 kg (bolbo de 272 mm com pontas).
- **GM 172 → 165 → 169 mm**; GZ máximo 247 mm a 120°; autorrecuperação de 5° a 175° nos dois eixos.
- Área ao vento: 197 cm² só o corpo; 242 cm² com crista, mastro e vela alinhada (+68 % face ao P02.1); 312 cm² com a
  vela de través.
- 16 peças impressas, 1,99 kg; 7 placas 3MF; laminados solares 125 cm² (P02.2: 180 cm²).
- Parede curva: tensão de aro com raio máximo de 135 mm, fator de segurança 101 em operação e 24 a 1 m de coluna.

### Corrigido
- `p02_2/cad/pack_print_gyrinus.py`: o LEIA-ME do pacote de impressão do P02.2 rev. B não listava a base do mastro nem
  as duas metades da bandeira; passa a listá-las (7 placas) e a indicar o tubo do mastro e o farol como comprados.

## [P02.2 GYRINUS rev. B — libré de sinalização e pitch de lançamento] — 21-12-2026

Pedido: tirar o aspeto militar por operar em águas públicas; bandeira de sinalização, luz branca e laranja, amarelo
e preto; e uma página de apresentação mais vendável.

### Alterado
- Libré de referência **"Sinal"**: casco superior e carapaça amarelos, resto preto; grafite (rev. A) e nevoeiro passam
  a librés alternativas (`LIBRES` em `gyrinus_params.py`; `cmf.json` com a cor de base de cada peça por libré).
- `p02_2/pitch/` reescrito como página de lançamento: cena acima/abaixo de água, explorador 3D com librés, vista
  explodida e traços do animal, engenharia (GZ, ganhos e custos), especificações, estado dos ensaios e pedidos.
  Os números continuam a vir de `data.json`.
- Linguagem "militar" retirada do documento de design, README e prancha (ADR-P02-09 marcado como revisto).

### Acrescentado
- CAD: `base_mastro`, `mastro_CF` (tubo Ø6/4, comprado), `bandeira_laranja` e `bandeira_branca` (impressas, rodam
  livres no mastro), `farol_LED` + lente (envelope, comprado); placa 3MF `7_mastro_bandeira`.
- Hidrostática: área ao vento com mastro e bandeira (alinhada e de través).
- [ADR-P02-12](p02/docs/adr/ADR-P02-12-libre-sinalizacao.md); risco R-P02.2-08; ensaio E-P02.2-09; §6.1 do documento.

### Resultados [C] (rev. A → rev. B)
- Deslocamento 6,74 → 6,72 kg; lastro 3,29 → 3,18 kg (bolbo 322 → 314 mm).
- **GM 177 → 165 mm** (P02.1: 172).
- GZ máximo 250 → 241 mm; autorrecuperação de 5° a 175° mantida.
- Peças impressas 14 → 17 (1,98 → 2,00 kg).
- Área ao vento 222 cm² com a bandeira alinhada (+54 % face ao P02.1).
- Cor e ritmo da luz por confirmar com a autoridade local [D].

## [P02.2 GYRINUS — pitch interativo] — 21-12-2026

### Acrescentado
- `p02_2/pitch/`: pitch interativo do GYRINUS (modelo 3D com vista explodida, cor grafite/nevoeiro e informação por
  peça; traços do besouro-girador ligados às peças; CMF; P02.1 → P02.2; curva GZ; massas; 14 peças impressas;
  riscos, ensaios e custo [E] do P02.1). Os números vêm de `data.json`, gerado por `export_pitch_data.py` a partir
  dos resultados, dos parâmetros, do CAD e do documento de design; corre no fim de `p02_2/run_all.sh`.
- `cmf.json` passa a dizer o material CMF de cada peça; `CMF_NEVOEIRO` (variante clara do R-P02.2-01) em `gyrinus_params`.

### Corrigido
- O comprimento do bolbo vinha de uma fórmula aproximada e o sólido levava 3,265 kg de enchimento em vez dos 3,29 kg
  pedidos pelo equilíbrio (−0,6 %). Agora acerta-se pelo volume do próprio sólido: corpo 215 → 217 mm (bolbo
  320 → 322 mm), deslocamento 6,72 → 6,74 kg, GM 176 → 177 mm, CG 170 → 171 mm abaixo do CB. STL, 3MF, STEP, renders,
  prancha, documento de design e ADR-P02-09/10 regenerados ou atualizados.

## [P02.2 GYRINUS — redesenho de produto] — 21-12-2026

Regresso à plataforma de superfície sem voo (o P03 fica como estudo arquivado). Redesenho de produto da P02.1
([p02_2/docs/P02.2-gyrinus-design.md](p02_2/docs/P02.2-gyrinus-design.md)): linguagem militar-futurista e minimalista
inspirada no besouro-girador (Gyrinus), tudo impresso em 3D, propulsores e hélices comprados, ferramentas de código
aberto. A função do P02.1 não muda: mesma linha de água (234 mm), propulsores, asas NACA, quilha e eletrónica.

### Adicionado
- `p02_2/cad/gyrinus.py` (build123d/OpenCascade): casco hexagonal em 2 segmentos com fundo e sapatas integrados,
  carapaça facetada com 2 rebaixos solares e sutura, friso laranja, esterno, condutas hexagonais, gaiola em favo,
  bolbo impresso em 2 metades; STEP e glTF com cores, STL na orientação de impressão, 6 placas 3MF com cor.
- `p02_2/gyrinus_hidro.py`: hidrostática e curvas GZ calculadas a partir do sólido de fabrico (voxelização), com o
  código de equilíbrio do P02.1; o lastro é resolvido e volta ao CAD. Resultados [C]: deslocamento 6,74 kg, GM 177 mm,
  GZ máx. 250 mm a 120°, autorrecuperação de 5° a 175°; facetas SF 3,3 com 1 m de coluna.
- Pacote `ORLA_P02_2_GYRINUS_impressao_3D.zip` (14 STL fechadas, 6 × 3MF, STEP, LEIA-ME).
- Estúdio de render PBR headless (`p02_2/render/studio.html`, three.js) e prancha de design gerada dos resultados.
- ADR-P02-09 (linguagem GYRINUS), ADR-P02-10 (lastro impresso com granalha), ADR-P02-11 (hidrostática do CAD);
  riscos R-P02.2-01…07 e ensaios E-P02.2-01…08.
- CI: lint de `p02_2` e execução da hidrostática com build123d.

### Alterado face ao P02.1
- 16 → 14 peças impressas; 4 → 2 O-rings no corpo (fundo integrado); saem as braçadeiras, a aranha e ≈ 8 parafusos.
- Lastro 2,63 kg de aço maciço → 3,29 kg de granalha + epóxi num bolbo impresso de 322 mm; área ao vento +21 %.
- Hélices de ensaio impressas → hélices compradas com os propulsores.

## [P03 — Voo e Amaragem (conceito)] — 21-12-2026

Nova versão: a ORLA descola de terra, voa até ao ponto, amara, fica na água a recolher e volta a voar para a base
quando chamada ([p03/docs/P03-voo-amaragem.md](p03/docs/P03-voo-amaragem.md)). Estudo de conceito: nada construído,
nenhum componente de voo escolhido (massas e rendimentos por classe [E]/[H]).

### Adicionado
- `p03/p03_params.py` (herda de `p02_params.py`) e `p03/p03_voo.py` → `p03/docs/resultados/p03_voo.md`: massa,
  pairar/subir/cruzeiro com vento, estudo hélice × bateria, flutuação e estabilidade, 4 estratégias para manter a
  posição, missão de referência, raio máximo por dias na água, flexão dos braços.
- Resultados [C]: MTOM 5,50 kg; pairar 601 W; bateria 6S3P 21700 de alta potência (220 Wh utilizáveis, 79/90 A);
  cruzeiro 15 m/s a 10 Wh/km; raio 7,1 km (pessimista 4,4 km); GM 216 mm na água; Hs ≤ 0,15 m;
  **não se autoendireita**; fundeada pela sonda, a estadia é limitada pelo tempo e não pela energia.
- `p03/cad/orla_p03.py`: modelo de conceito (quadricóptero em X, hélices 18", corpo Ø160 P02.1, 4 flutuadores-pés
  com túneis dos propulsores aquáticos, guincho e sonda) → STEP, GLB e 2 renders; `p03/run_all.sh`.
- ADR-P03-01 (configuração quad-trimarã), ADR-P03-02 (bateria única), ADR-P03-03 (sonda-âncora),
  ADR-P03-04 (regulamentação: VLOS/A3; BVLOS só com autorização da ANAC [D]).
- Plano de ensaios E-P03-01…10 (+02b), riscos R-P03-01…10, custo indicativo dos acréscimos [E], roteiro P03.0–P03.2.
- CI: lint e execução de `p03_voo.py`.

## [P02.1 — corpo estanque impresso] — 21-12-2026

Todos os componentes estruturais passam a ser impressos em 3D, incluindo o tubo do corpo e a tampa inferior
([ADR-P02-08](p02/docs/adr/ADR-P02-08-corpo-impresso.md)).

### Alterado
- Tubo do corpo: PVC-U comprado → ASA maciço impresso, Ø160 × 4 mm, em 2 segmentos (165 + 150 mm) com junta de
  meia-espessura de 15 mm colada a epóxi; alternativa numa só peça para impressoras com Z ≥ 300 mm.
- Tampa inferior: POM maquinado → ASA maciço impresso, mesma geometria.
- Marcação "ORLA P02 / SOLAR" em relevo impresso com o tubo.
- Corpo 0,28 kg mais leve → lastro 2,30 → **2,63 kg** (varão Ø50 × 171 mm); deslocamento 6,02 kg;
  GM 154 → **172 mm**; GZ máx. 210 → 228 mm a 120°.
- BOM: saem o tubo PVC e o bujão POM, entra a selagem a epóxi; peças impressas 1,1 → 2,2 kg de ASA;
  total estimado [E] 386–1 552 € → **397–1 506 €**.
- Pacote de impressão: 19 STL (16 peças estruturais, 2 hélices de ensaio e o tubo inteiro como alternativa),
  STEP e LEIA-ME com parâmetros das peças estanques e montagem do corpo. Vista explodida com 20 itens.

### Adicionado
- `p02_naval.py` §6d: verificação do corpo impresso (pressão exterior, encurvadura, flexão entre camadas, junta colada).
- Risco R-P02-11 (fuga pelo corpo impresso), mitigado pelo ensaio E-P02-03 antes da eletrónica.

## [P02.1 — pitch interativo e pacote de impressão 3D] — 21-12-2026

### Adicionado
- `p02/pitch/index.html`: pitch interativo (página única) com modelo 3D rodável e clicável, simulador de balanço de
  energia (deriva, mês, diâmetro da tampa solar, consumo base), configurador de custo do protótipo, curva GZ,
  verificações estruturais e plano de ensaios E-P02-01…09.
- `p02/pitch/export_pitch_data.py`: gera `data.json` a partir de `p02_naval`, `p02_params`, dos resultados e do BOM
  (nenhum número escrito à mão) e `modelo_p02_1.json` (o GLB em JSON, não versionado) para a página.

- `p02/cad/pack_print_p02_1.py` → `p02/out/ORLA_P02_1_impressao_3D.zip`: 15 STL na orientação de impressão
  (verificadas como sólidos fechados), STEP editáveis e LEIA-ME com material, cor, orientação, dimensões, massa e
  fixações.

### Alterado
- Hélices exportadas com o eixo na vertical para impressão (`PRINT_ORIENT`).

### Notas
- O simulador usa o modelo estacionário do relatório naval (§7) e reproduz a sua tabela (ex.: 5 cm/s → 13 Wh/dia;
  só com sol em março ≈ 1,3 cm/s). Os custos continuam estimativas [E] sem cotações; o ponto médio da configuração
  provável (acústica, célula de condutividade própria, LoRa, tampa inferior em oficina externa) é ≈ 840 €.

## [P02.1 — Twin Wing Propulsion] — 21-12-2026

Evolução da plataforma de superfície ORLA P02 (solar): nova arquitetura de propulsão e estabilidade com duas asas
laterais submersas, microthrusters com conduta nas pontas e quilha central com gaiola aberta de sensores e lastro.
Documento principal: [p02/docs/P02.1-twin-wing-propulsion.md](p02/docs/P02.1-twin-wing-propulsion.md).

> A documentação anterior "ORLA P02 SOLAR" e o render de referência **não foram recebidos**; a base P02 foi assumida
> (hipótese declarada no §0 do documento) e todo o modelo é paramétrico para ser reajustado.

### Adicionado
- `p02/p02_params.py`: fonte única de parâmetros para cálculos e CAD.
- `p02/p02_naval.py`: hidrostática por amostragem volumétrica, CG/CB/GM, curvas GZ 0–175° nos dois eixos,
  autorrecuperação, períodos naturais, resistência ao avanço e à deriva, deriva por vento, modelo de propulsor,
  binário diferencial, estudo de envergadura, esforços na raiz das asas, na quilha e na ligação amovível, energia e
  autonomia, estudo da tampa solar, impacto da propulsão nas medições.
- `firmware/lib/orla_nav`: controlador de navegação em C99 (TRANSIT/DRIFT/CORRECT/RETURN_HOME/SAFE, PD de rumo com
  giroscópio, misturador diferencial, geocerca com histerese, janela silenciosa com assentamento) + `tests/test_nav.c`
  (16 verificações) + alvo `navlib` (biblioteca partilhada).
- `p02/p02_station_keeping.py`: simulação 3-DOF de 24 h que usa o controlador C via ctypes (correntes, rajadas, maré).
- `p02/cad/orla_p02_1.py`: modelo CadQuery paramétrico com as cores da identidade; STEP da montagem, GLB, STEP/STL das
  peças (STL na orientação de impressão); `drawing_p02_1.py` (desenho cotado A3); `exploded_sheet_p02_1.py` (vista
  explodida com balões); `cad/render/` (render headless three.js).
- `p02/hardware/bom_p02_1.csv` + `bom_p02_1.py`: lista de materiais com custos **estimados** [E] (sem cotações).
- `p02/run_all.sh`: regenera todos os resultados pela ordem correta.
- ADR-P02-01 … ADR-P02-07; plano de ensaios E-P02-01 … 09; riscos R-P02-01 … 10.

### Decisões de dimensionamento
- Eixos dos propulsores a ±175 mm (folga 1,0 × OD), envergadura 408 mm; asas NACA 0015, corda 100 → 75 mm.
- Imersão do eixo dos propulsores 209 mm → linha de água a z = 234 mm → lastro 2,30 kg de aço.
- Massa 5,97 kg; GM ≈ 154 mm; autorrecuperação de 0° a 175°.
- Quilha com espinha de 2 tubos CF Ø8/6 e carenagens segmentadas; asa ligada por longarina encaixada 22 mm na sapata.

### Corrigido durante o desenvolvimento (rastreabilidade)
- Malha de rumo só proporcional instável (amortecimento de guinada ≈ 0) → termo do giroscópio obrigatório.
- Interrupções repetidas das janelas silenciosas em r_hard → histerese (contagem por evento).
- Cobertura de células solares 65 % → **52 %** medida no CAD (painel 3,2 → 2,5 Wp).
- Massas das peças impressas no modelo naval acertadas com os volumes do CAD (tampa 0,30 → 0,45 kg).
- Ligação da asa só por lingueta impressa (55 MPa no manuseamento) → longarina encaixada (5,5 MPa de contacto).
- Longarina Ø10 não cabia na ponta da asa → Ø8 e corda de ponta 75 mm.

### Conclusões que mudam a operação
- Manter posição é dominado pela deriva por vento: 18–37 Wh/dia com vento de 3–8 m/s, acima do excedente solar.
  Operação contínua só com sol limita-se a vento fraco; caso contrário, missões de 1–3 dias ou fundear.
- Em dezembro o balanço solar da tampa Ø176 é negativo mesmo sem propulsão (ADR-P02-03 provisório).

## [V0.1] — 21-12-2026

Primeira versão do projeto ORLA (garrafa Ø100 × 350 mm, modos Bottom/Column/Drift).

### Adicionado
- Documentação de engenharia docs/00–15 e ADR-001 … ADR-009 (metodologia [F]/[D]/[H]/[E]/[C]).
- Protocolo acústico ORLA-AP v0.1 em C99 (firmware/lib/orla_proto, fila store-and-forward) e Python (gateway/),
  com vetores de teste cruzados e ACK cumulativo + seletivo.
- Prova de conceito software-in-the-loop garrafa ↔ gateway (sim/poc_two_devices.py), simulações MAC e FH-BFSK.
- Calculadoras de energia (5/15/30/60 min), mecânica do casco e balanço de ligação acústica.
- CAD paramétrico CadQuery da garrafa, STEP/STL e desenho cotado.
- BOM V0.1 sem preços (por cotar) e CI.
