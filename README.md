# Calendário da Casa no Lago

Página com as datas livres e os valores da Casa no Lago, para o link da bio do Instagram. O hóspede escolhe as datas e o número de casais, vê o total e reserva pelo WhatsApp.

Tudo o que muda fica no arquivo `calendario.json`. O site se atualiza sozinho em cerca de 1 minuto depois de salvar.

## Marcar uma reserva

As datas ocupadas vêm da agenda "Reservas Casa no Lago" do Google Agenda. A cada 30 minutos o GitHub lê essa agenda e atualiza o site. Do Google Agenda sai só a data: nome, título e anotações do evento nunca vão para o site.

- **Evento com horário** (o jeito certo): da chegada até a saída, por exemplo de 15/01 14h a 18/01 11h. Bloqueia as noites de 15, 16 e 17. O dia 18 fica livre para outro hóspede chegar.
- **Evento de dia inteiro**: cada dia do evento é uma noite ocupada. De 15/01 a 17/01 bloqueia as noites de 15, 16 e 17.
- **Cancelou**: apague o evento. A data volta a ficar livre na próxima leitura.

O link secreto da agenda fica guardado no segredo `GCAL_ICS_URL` do repositório (Settings → Secrets and variables → Actions). Sem ele, o site mantém as datas que já estão em `ocupadas`.

Para forçar uma leitura na hora: Actions → Sincronizar agenda e publicar → Run workflow.

## Mudar valores

- `precos.meio_de_semana`: diárias de segunda a quinta, por número de casais.
- `precos.fim_de_semana`: diárias de sexta, sábado, domingo e feriados.
- `colchao_extra`: valor do colchão extra. `colchao_extra_cobranca` pode ser `estadia` (cobra uma vez) ou `noite` (cobra por diária).
- `minimo_noites`: mínimo de diárias.

## Feriados

Em `feriados`, cada data deixa com valor de fim de semana a noite do feriado e a da véspera.
