from pathlib import Path
import json
here=Path(__file__).resolve().parent
source=json.loads((here.parent/'fontes_publicas/fluidos_fichas.json').read_text())
points=[]
for f in source['fluids']:
    if f['id']=='SYLTHERM_XLT':
        for p in f['coincident_property_points']:
            if p['temperature_C'] in [-60,-40,-20,0,10,20,40]:
                points.append({'id':'SYLTHERM_XLT','T_C':p['temperature_C'],**{k:p[k] for k in ['rho_kg_m3','cp_J_kgK','mu_Pa_s','k_W_mK']},'fonte':'https://cms.chempoint.com/getmedia/27813f61-a6d3-4fa3-89d5-0999af23ce4a/SylthermXLTBrochure.pdf.aspx','pagina':'Tabela5; impressa14; PDFindice12','natureza':'propriedades_tipicas_liquido_saturado'})
    if f['id']=='RENOLIN_FECC_5_SYNTH_US_BROCHURE':
        for p in f['coincident_property_points']:
            points.append({'id':f['id'],'T_C':p['temperature_C'],**{k:p[k] for k in ['rho_kg_m3','cp_J_kgK','mu_Pa_s','k_W_mK']},'fonte':'https://wwwfuchscom-94ba.kxcdn.com/fileadmin/us/product-data/Single-Phase-Immersion-Cooling-Fluids_Brochure_US.pdf','pagina':'6','natureza':'propriedades_tipicas_versao_US_nao_misturada_com_UK'})
for t,rho,cp,k,mu_mpas in [(-30,1064.83,3339,.3246,172.8273),(-20,1061.71,3378,.3336,73.0193),(10,1049.25,3493,.3560,10.6481),(40,1032.17,3609,.3716,3.1103)]:
    points.append({'id':'DOWFROST_50pct_PG_volume','T_C':t,'rho_kg_m3':rho,'cp_J_kgK':cp,'k_W_mK':k,'mu_Pa_s':mu_mpas/1000,'fonte':'https://www.dow.com/content/dam/internal/documents/180/180-01592-05-dowfrost-technical-data-sheet.pdf','pagina':'2','natureza':'propriedades_tipicas; 50pct_PG_volume_nao_50pct_produto'})
config={
 'projeto':'Project Beats GPT 2031','rodada':'R005','modelos':['W007','W008','W009'],
 'fronteiras':['W007 propriedades publicadas em temperaturas coincidentes, constantes para o cálculo local; não curvas interpoladas','W008 exemplo hipotético com taxas de capacidade térmica explícitas; não catálogo de trocador','W009 rede hipotética de quatro nós, propriedades constantes independentes de produto; nenhuma curva comercial extrapolada para partida fria','A rede não resolve pressão, vazão, mudança de fase, química da bateria, degradação dielétrica, tensões ou eletrônica interna','Calor de perdas do motor é entrada térmica; trabalho mecânico exportado não é recuperado; calor não conta de novo como energia elétrica','Não há extrapolação de W007 a todos os estados de W009; não são um simulador multiphysics acoplado'],
 'propriedades_publicadas':points,
 'hidraulica':{'calor_transportado_W':100,'delta_T_K':5,'comprimento_m':2,'diametros_m':[.004,.006,.008],'eficiencia_bomba':.3,'limiar_Re_laminar':2300,'hipoteses':['fluido Newtoniano incompressível no ponto de tabela','tubo circular reto uniforme com escoamento laminar desenvolvido','mu/rho/cp fixados na temperatura tabulada representativa','não inclui perdas de entrada, trocador, conexões, válvulas, filtros, mangueiras deformáveis ou calor adicionado pela própria bomba','Lentrada=0.05ReD é estimativa de ordem de grandeza, não correção de perda','η=.3 é hipótese, não curva de bomba; não inclui potência eletrônica de repouso da bomba']},
 'trocador':{'fontes_C':[8,20,35],'destino_C':10,'C_fonte_W_K':10,'C_destino_W_K':20,'UA_W_K':[2,5,10,20,40],'tipo':'contracorrente; monofásico; cp constantes; sem perdas ambientais; taxas de capacidade m_dot*cp especificadas'},
 'rede_hipotetica':{
  'duracao_s':14400,'passos_s':[10,5],
  'capacidades_J_K':[6000,2400,10000,1200],
  'composicao_capacidades':['imersão:2L*rho800*cp2000+2800J/K sólidos =6000J/K','transporte:0.4L*rho1050*cp3500+930J/K sólidos=2400J/K','bateria equivalente:10kg*1000J/kgK=10000J/K','superfície/dreno seco:3kg*400J/kgK=1200J/K; sem gelo'],
  'G_envoltoria_W_K':[.2,.1,.15,.3],
  'UA_trocador_W_K':10,'C_fluxo_imersao_W_K':10,'C_fluxo_transporte_W_K':20,
  'taxas_fluxo_hipoteticas':['imersão:mdot=.005kg/s,cp2000 ->10W/K, aproximadamente0.375L/min com rho800','transporte:mdot=20/3500kg/s,cp3500 ->20W/K, aproximadamente0.32653L/min com rho1050'],
  'bateria_alvo_C':10,'faixa_proporcional_bateria_K':5,'G_bateria_max_W_K':.8,'ramo_bateria_max_W':20,
  'dreno_alvo_C':5,'faixa_proporcional_dreno_K':5,'G_dreno_max_W_K':1.5,'ramo_dreno_max_W':25,
  'G_radiador_max_W_K':3,'radiador_abertura_inicio_C':15,'radiador_abertura_fim_C':25,
  'limite_modulacao_inicio_C':55,'limite_modulacao_fim_C':65,'limiar_diagnostico_imersao_C':60,
  'aquecedor_imersao_max_W':80,'aquecedor_transporte_max_W':20,'aquecedor_imersao_alvo_C':25,'aquecedor_transporte_alvo_C':15,'faixa_proporcional_aquecedor_K':5,
  'limites_interpretacao':['Todos os coeficientes e alvos desta rede são hipóteses de investigação, não limites de células/computadores/materiais','Mistura perfeita em cada nó, sem temperatura de junção de chip, filmes, pontos quentes ou atraso de transporte','Trocador modelado quase estacionário com UA e taxas de capacidade constantes; potência de bomba fixa hipotética, não derivada de W007','Radiador tem G prescrito; não é demonstração de capacidade da colmeia nem de convecção natural','Dreno é massa seca sem depósito, água, calor latente ou vazão; temperatura não demonstra degelo/drenagem real','Fonte quente e destino frio trocam calor com sinal físico; a rota de aquecimento de bateria/dreno bloqueia fluxo invertido','Partida fria pressupõe transporte de líquido viável em toda a faixa, uma hipótese a qualificar com circuito real','Não há bomba de calor; energia elétrica dos aquecedores é integralmente contada como calor no nó, η1 hipotético','Controlador contínuo proporcional ilustrativo, sem saturação de pressão ou autorização temporal, não substitui supervisor W003/R004','Caso de falha sem resposta é contrafactual de estresse; não autoriza a operação de equipamento acima de limites reais']
 },
 'cenarios_transientes':[
  {'id':'S1_carga','T_ambiente_C':-40,'T_inicial_C':[25,15,-5,-10],'P_eletronica_W':80,'P_perdas_motor_W':25,'P_autocalor_bateria_W':2,'bombas_dissipacao_W':[.7,1.3]},
  {'id':'S2_carga_dreno','T_ambiente_C':-40,'T_inicial_C':[25,15,-5,-10],'P_eletronica_W':80,'P_perdas_motor_W':25,'P_autocalor_bateria_W':2,'bombas_dissipacao_W':[.7,1.3],'pedido_dreno_intervalo_s':[1800,7200]},
  {'id':'S3_conservacao','T_ambiente_C':-40,'T_inicial_C':[30,20,10,5],'P_eletronica_W':20,'P_perdas_motor_W':0,'P_autocalor_bateria_W':.5,'bombas_dissipacao_W':[.4,.6]},
  {'id':'S4_partida_fria','T_ambiente_C':-40,'T_inicial_C':[-40,-40,-40,-40],'P_eletronica_W':0,'P_perdas_motor_W':0,'P_autocalor_bateria_W':0,'bombas_dissipacao_W':[.7,1.3],'preaquecimento':True},
  {'id':'S5_radiador_falha_sem_resposta','T_ambiente_C':-40,'T_inicial_C':[25,15,-5,-10],'P_eletronica_W':80,'P_perdas_motor_W':25,'P_autocalor_bateria_W':2,'bombas_dissipacao_W':[.7,1.3],'falha_radiador_s':3600},
  {'id':'S6_radiador_falha_limitador','T_ambiente_C':-40,'T_inicial_C':[25,15,-5,-10],'P_eletronica_W':80,'P_perdas_motor_W':25,'P_autocalor_bateria_W':2,'bombas_dissipacao_W':[.7,1.3],'falha_radiador_s':3600,'limitador_local':True,'P_eletronica_minima_W':10}
 ]
}
config['cenarios_transientes'].append({**config['cenarios_transientes'][3], 'id':'S7_partida_ramo_ampliado', 'parametros_rede':{'ramo_bateria_max_W':60,'G_bateria_max_W_K':2.4}})
config['cenarios_transientes'].append({**config['cenarios_transientes'][5], 'id':'S8_falha_limitador_antecipado', 'parametros_rede':{'limite_modulacao_inicio_C':45,'limite_modulacao_fim_C':55}})
(here/'configuracao.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
print(len(points))
