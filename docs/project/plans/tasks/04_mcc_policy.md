# Задача 4. Политика: MCC ↔ индустрия и забранени дейности

[← Индекс на плана](../01_epic_plan.md)

> **Статус (21.12): не е започната. Група G3.** Решение: 6 MCC кода, всеки към една индустрия, в малък `mcc.yaml` за демото. Таблицата с 19 кода и забранените MCC е теория.

---

**Цел.** Да опишем кои индустрии са допустими за всеки MCC (основната проверка) и кои дейности се отказват по политика — като конфигурация (база знания), отделена от модела.

**Логика.**

1. **Ограничен dropdown.** Търговецът избира MCC от ограничен списък. Забранените MCC изобщо **не са** в списъка.
2. **Всеки MCC сочи към допустими категории** на модела. Предложение (за финализиране):
   | MCC | Описание | Допустими категории |
    |---|---|---|
    | 7372 | Computer programming, data processing | Information Technology |
    | 5734 | Computer software stores | Information Technology, Consumer Discretionary |
    | 8111 | Legal services | Professional Services |
    | 8931 | Accounting, auditing, bookkeeping | Professional Services, Financials |
    | 8999 | Professional services (NEC) | Professional Services, Corporate Services |
    | 7399 | Business services (NEC) | Corporate Services, Commercial Services & Supplies |
    | 7392 | Management, consulting, PR | Corporate Services, Media, Marketing & Sales |
    | 7311 | Advertising services | Media, Marketing & Sales |
    | 8099 | Medical services (NEC) | Healthcare |
    | 4214 | Motor freight carriers, trucking | Transportation & Logistics |
    | 4215 | Courier services | Transportation & Logistics |
    | 4900 | Utilities | Energy & Utilities |
    | 5411 | Grocery stores | Consumer Staples |
    | 5691 | Clothing stores | Consumer Discretionary |
    | 5999 | Misc. specialty retail | Consumer Discretionary, Consumer Staples |
    | 5085 | Industrial supplies | Industrials, Materials |
    | 5051 | Metal service centers | Materials |
    | 7349 | Cleaning, maintenance | Commercial Services & Supplies |
    | 6300 | Insurance sales | Financials |
3. **Забранени по политика** (не са в dropdown):
   - 7995 Betting / gambling;
   - 5967 Inbound teleservices (adult);
   - 7273 Dating / escort;
   - 5912 и 5122 Pharmacies / drugs.
   - За оръжия няма отделен MCC. Те често се крият зад 5999 или 5941, затова проверката по съдържание е нужна.
4. **Политиката отказва всички тези категории, дори при лиценз.** Това е бизнес решение на компанията и го записваме изрично.
5. **Всичко е в `config/mcc.yaml` и `config/policy.yaml`.** Промяна в политиката не изисква преобучение на модела.

**Резултат.** `config/mcc.yaml`, `config/policy.yaml` и раздел в документа „Политика като конфигурация“.

**Приемане.** Всеки MCC от dropdown има поне една допустима категория. Забранените категории са само в конфигурацията, не в кода.

---
