# Processed data

Chapter-local versioned paths hold frozen normalized panels used as build inputs (panel.csv, quarterly_panel.csv where applicable) and reviewed derived/rolling tables. CH-02 stores its normalized observations directly. The wide convenience tables are not the normalized observation contract; replay reconstructs every chapter's long-form bundle under build/. See [data contract](../../docs/DATA_CONTRACT.md) and [replay/export](../../tools/README.md).

CSV header templates are contract fixtures, not datasets. Reconcile geography, units, period types, series definitions and vintages before joining chapters.
