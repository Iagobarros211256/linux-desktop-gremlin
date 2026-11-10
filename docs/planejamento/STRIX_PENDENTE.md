# Backlog — Uso futuro do Strix | Linux Desktop Gremlin

**ID:** GRM-STRIX-001  
**Prioridade:** P3 — baixa  
**Responsável/condição:** Projeto próprio

## Para que usar

Auditar eventuais superfícies HTTP, IPC e integrações do assistente desktop quando houver endpoints de rede.

## Cenários de segurança propostos (não são falhas confirmadas)

- Comunicações locais entre Gremlin e Stego.
- Autorização de comandos enviados por sockets/serviços auxiliares.
- Exposição de serviços de debugging ou endpoints HTTP locais.

## Como usar (plano futuro)

1. Primeiro mapear interfaces e identificar se são HTTP ou componentes locais puros.
2. Aplicar Strix somente onde houver aplicação/API compatível, em conta de teste ou VM descartável.
3. Usar análise estática e testes específicos para Qt/Wayland/XWayland e IPC fora do alcance do Strix.

## Restrições específicas

Não tratar Strix como auditoria do desktop inteiro; não permitir acesso irrestrito ao sistema Nobara real.

## Critérios de aceite para um piloto futuro

- [ ] Proprietários/responsáveis aprovaram o escopo, os endpoints, contas e limites.
- [ ] Ambiente de teste isolado e com restauração documentada.
- [ ] Dados e credenciais sintéticos; revisão de privacidade do provedor LLM.
- [ ] Configuração, custo e tempo máximos definidos.
- [ ] Execução piloto registrada com versão do Strix, alvos, logs e evidências.
- [ ] Achados classificados em **confirmado**, **não reproduzido** ou **fora do escopo**.
- [ ] Correções e testes de regressão revisados antes de eventual uso recorrente.
- [ ] Decisão de prosseguir, limitar ou descartar documentada.

## Situação e governança

- **Status:** PENDENTE — avaliação futura; não instalado, não integrado e não executado neste projeto.
- **Data de registro:** 2026-11-09.
- **Ferramenta:** [Strix (usestrix/strix)](https://github.com/usestrix/strix), pentesting automatizado com agentes de IA.
- **Natureza do registro:** proposta técnica, não requisito implementado ou teste concluído.
- **Autorização:** testar somente código, serviços e ambientes próprios ou com autorização explícita dos responsáveis, delimitando por escrito o escopo.
- **Ambiente:** preferir laboratório isolado e reversível, nunca produção, com usuários, documentos e dados sintéticos.
- **Privacidade e custos:** revisar o código, dependências, permissões, política de envio de conteúdo ao provedor LLM, retenção, custos, limites de execução e logs antes de configurar qualquer chave.
- **Impactos:** o Strix pode enviar requisições com efeitos colaterais e tentar explorações; aplicar rate limit, backups/snapshots e rollback.
- **Validação:** separar hipótese/sinal de vulnerabilidade de evidência confirmada; reproduzir e corrigir manualmente antes de declarar resultado.
- **Operações:** este registro **não** autoriza scans, instalação, alteração de repositórios, push/pull, CI, deploy, acesso a dados reais ou alteração de bancos.
