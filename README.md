# Calendário da Casa no Lago

Página com as datas livres e os valores da Casa no Lago, para o link da bio do Instagram. O hóspede escolhe as datas e o número de casais, vê o total e reserva pelo WhatsApp.

Tudo o que muda fica no arquivo `calendario.json`. O site se atualiza sozinho em cerca de 1 minuto depois de salvar.

## Marcar uma reserva

Em `ocupadas`, acrescente a chegada e a saída no formato ano-mês-dia:

```json
{ "inicio": "2027-01-15", "fim": "2027-01-18" }
```

A noite do dia da saída continua livre, porque outro hóspede pode chegar nesse dia. Depois troque `atualizado_em` pela data de hoje.

## Mudar valores

- `precos.meio_de_semana`: diárias de segunda a quinta, por número de casais.
- `precos.fim_de_semana`: diárias de sexta, sábado, domingo e feriados.
- `colchao_extra`: valor do colchão extra. `colchao_extra_cobranca` pode ser `estadia` (cobra uma vez) ou `noite` (cobra por diária).
- `minimo_noites`: mínimo de diárias.

## Feriados

Em `feriados`, cada data deixa com valor de fim de semana a noite do feriado e a da véspera.
