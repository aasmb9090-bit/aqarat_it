# Aqarat IT Help Desk frontend

React + TypeScript app served by Frappe at `/it-helpdesk`. It is described by the app's `registry.py`
(documents, columns, forms, actions, home tiles) and talks to `aqarat_it.app_api.*` only.

```bash
npm ci
npm run dev          # http://localhost:8080/legal/ proxied to the bench (AQARAT_BENCH_URL)
npm run build        # -> ../aqarat_it/public/frontend (served as /assets/aqarat_it/frontend/)
npm test             # csv / i18n / api client unit tests
```

Translations: write UI text as `t("English text")`; add the Arabic to `../legal/translations/ar.csv`
and run `python3 ../scripts/check_translations.py`.

Palette (from the logo) lives in `src/styles/index.css`: indigo `#383e97`, orange `#ee8023`, light green `#9dcc6d`, black `#1b1b19`.
