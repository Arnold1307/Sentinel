# Runbook shop-backend

## ShopVerfuegbarkeit

1. Letztes Release ansehen. Lag es kurz vor dem Alarm? Dann mit `slipway deploy` auf die vorige Version zurück.
2. Datenbank erreichbar? Verbindungen und Plattenplatz prüfen.
3. Incident eröffnen: `phoenix open --service shop-backend --severity S2 --ic <Person>`.
