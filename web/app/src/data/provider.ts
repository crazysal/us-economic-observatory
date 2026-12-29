import {
  manifestSchema,
  packSchema,
  recipeSchema,
  selectionKey,
  type Pack,
  type Release,
  type Selection,
  type SelectionResult,
  type Measure,
  type InvestigationRecipe,
  type InvestigationResult,
  type Disposition,
} from "../domain/contracts";
import type { EvidenceProvider, MeasureQuery, MeasureRef } from "./port";

import { validateTopology, connectionsFor } from "../domain/topology";
import { searchRank } from "../domain/indicatorSearch";
import { reasons } from "../domain/dispositions";
function empty(
  selection: Selection,
  disposition: Disposition,
): SelectionResult {
  return {
    selection,
    disposition,
    reason: reasons[disposition],
    observation_status: null,
    value: null,
    unit: null,
    period: null,
    anchor_period: null,
    field_id: null,
    source_ids: [],
    observation_refs: [],
    canonical_refs: [],
  };
}
export class StaticEvidenceProvider implements EvidenceProvider {
  private manifest?: Promise<Release[]>;
  private packs = new Map<string, Promise<Pack>>();
  constructor(private readonly load: (asset: string) => Promise<unknown>) {}
  listReleases() {
    return (this.manifest ??= this.load("index.json").then(
      (raw) => manifestSchema.parse(raw).releases,
    ));
  }
  private pack(release: string): Promise<Pack> {
    const existing = this.packs.get(release);
    if (existing) return existing;
    const pending = this.listReleases().then(async (releases) => {
      const entry = releases.find((r) => r.release_id === release);
      if (!entry) throw new Error("Unknown evidence release");
      const pack = packSchema.parse(await this.load(entry.asset));
      if (
        pack.release_id !== release ||
        pack.cutoff !== entry.cutoff ||
        entry.asset !== release + ".json"
      )
        throw new Error("Release manifest mismatch");
      const ids = new Set(pack.catalog.map((m) => m.metric_id));
      if (
        ids.size !== pack.catalog.length ||
        new Set(pack.selections.map((r) => selectionKey(r.selection))).size !==
          pack.selections.length
      )
        throw new Error("Duplicate evidence keys");
      for (const row of pack.selections) {
        const m = pack.catalog.find(
          (m) => m.metric_id === row.selection.metric_id,
        );
        if (
          row.disposition !== "allow" ||
          !m?.definition ||
          !m.slots.some(
            (s) => s.year === row.selection.year && s.disposition === "allow",
          ) ||
          row.source_ids.some((id) => !Object.hasOwn(pack.sources, id))
        )
          throw new Error("Unsafe evidence projection");
        if ("anchor_year" in row.selection) {
          const anchor = row.selection.anchor_year;
          if (
            !m.slots.some((s) => s.year === anchor && s.disposition === "allow")
          )
            throw new Error("Unsafe anchor");
        }
      }
      const guide = pack.content.indicator_guide;
      const levels = new Set(
        pack.selections
          .filter((r) => r.selection.operation === "level")
          .map((r) => r.selection.metric_id),
      );
      if (Object.keys(pack.content.aliases).some((id) => !ids.has(id)))
        throw new Error("Unknown alias measure");
      if (guide) {
        const domains = guide.groups.flatMap((group) => group.domains);
        const knownDomains = new Set(pack.catalog.map((m) => m.domain));
        if (
          guide.release_id !== release ||
          new Set(guide.groups.map((g) => g.id)).size !== guide.groups.length ||
          domains.length !== knownDomains.size ||
          new Set(domains).size !== domains.length ||
          domains.some((d) => !knownDomains.has(d)) ||
          Object.keys(guide.profiles).some((id) => !levels.has(id))
        )
          throw new Error("Unsafe indicator guide");
      }
      const curated = new Set(pack.content.investigations.map((r) => r.id));
      const allowed = new Set(
        pack.selections.map((r) => selectionKey(r.selection)),
      );
      if (
        curated.size !== pack.content.investigations.length ||
        pack.content.investigations.some(
          (r) =>
            r.recipe.release_id !== release ||
            r.recipe.selections.some((s) => !allowed.has(selectionKey(s))) ||
            r.related.some((id) => id === r.id || !curated.has(id)),
        )
      )
        throw new Error("Unsafe curated investigation");
      validateTopology(pack);
      return pack;
    });
    this.packs.set(release, pending);
    void pending.catch(() => this.packs.delete(release));
    return pending;
  }
  async getIndicatorTopology(release: string) {
    return (await this.pack(release)).topology;
  }
  async getRelatedIndicators(ref: MeasureRef) {
    const topology = await this.getIndicatorTopology(ref.release_id);
    return topology && connectionsFor(topology, ref.metric_id);
  }
  async getContent(release: string) {
    return (await this.pack(release)).content;
  }
  async searchMeasures(query: MeasureQuery) {
    const pack = await this.pack(query.release_id);
    return pack.catalog
      .filter(
        (m) =>
          (!query.domain || m.domain === query.domain) &&
          (!query.availableOnly ||
            pack.selections.some(
              (r) =>
                r.selection.metric_id === m.metric_id &&
                r.selection.operation === "level",
            )),
      )
      .map((m) => ({
        m,
        rank: searchRank(
          query.text ?? "",
          m,
          pack.content.aliases[m.metric_id] ?? [],
          pack.content.indicator_guide?.profiles[m.metric_id]?.title,
        ),
      }))
      .filter(({ rank }) => rank >= 0)
      .sort((a, b) => b.rank - a.rank)
      .map(({ m }) => m);
  }
  async getMeasure(ref: MeasureRef) {
    return (await this.pack(ref.release_id)).catalog.find(
      (m) => m.metric_id === ref.metric_id,
    );
  }
  async getCapabilities(ref: MeasureRef) {
    const selections = (await this.pack(ref.release_id)).selections
      .filter((r) => r.selection.metric_id === ref.metric_id)
      .map((r) => r.selection);
    return {
      levels: selections.filter((s) => s.operation === "level"),
      changes: selections.filter(
        (s) => s.operation === "frozen_percent_change",
      ),
    };
  }
  async getSource(release: string, id: string) {
    const p = await this.pack(release);
    return Object.hasOwn(p.sources, id) ? p.sources[id] : undefined;
  }
  private resolveSelection(pack: Pack, s: Selection): SelectionResult {
    const m = pack.catalog.find((m) => m.metric_id === s.metric_id);
    if (!m) return empty(s, "unknown_measure");
    const slot = m.slots.find((x) => x.year === s.year);
    if (!slot) return empty(s, "unavailable");
    if (slot.disposition !== "allow") return empty(s, slot.disposition);
    const found = pack.selections.find(
      (r) => selectionKey(r.selection) === selectionKey(s),
    );
    if (found) return found;
    if (s.operation === "frozen_percent_change" && "anchor_year" in s) {
      const anchor = m.slots.find((x) => x.year === s.anchor_year);
      if (!anchor) return empty(s, "unavailable");
      if (anchor.disposition !== "allow") return empty(s, "withheld");
      const denied = m.denied_comparisons.find(
        (d) => d.year === s.year && d.anchor_year === s.anchor_year,
      );
      if (denied) return empty(s, denied.disposition);
    }
    return empty(s, "operator_not_enabled");
  }
  async resolveInvestigation(
    input: InvestigationRecipe,
  ): Promise<InvestigationResult> {
    const recipe = recipeSchema.parse(input);
    const pack = await this.pack(recipe.release_id);
    const results = recipe.selections.map((s) =>
      this.resolveSelection(pack, s),
    );
    const alignment_status = results.some((r) => r.disposition !== "allow")
      ? "incomplete"
      : recipe.alignment === "native"
        ? "native"
        : new Set(
              results.map((r) => JSON.stringify([r.period, r.anchor_period])),
            ).size === 1
          ? "matched"
          : "incompatible_periods";
    return {
      schema: "investigation-result/v1",
      release_id: pack.release_id,
      cutoff: pack.cutoff,
      recipe,
      results,
      alignment_status,
      interpretation: "exploratory",
    };
  }
}
export function createStaticProvider(): EvidenceProvider {
  const root = new URL(import.meta.env.BASE_URL, window.location.href);
  return new StaticEvidenceProvider(async (asset) => {
    const response = await fetch(new URL("evidence/" + asset, root));
    if (!response.ok) throw new Error("Evidence bundle could not be loaded");
    return response.json();
  });
}
