import type {
  Content,
  IndicatorTopology,
  TopologyGroup,
  IndicatorRelation,
  InvestigationRecipe,
  InvestigationResult,
  Measure,
  Release,
  SelectionCapabilities,
  Source,
} from "../domain/contracts";
export type MeasureRef = { release_id: string; metric_id: string };
export type MeasureQuery = {
  release_id: string;
  text?: string;
  domain?: string;
  availableOnly?: boolean;
};
export interface EvidenceProvider {
  listReleases(): Promise<Release[]>;
  getContent(release: string): Promise<Content>;
  getIndicatorTopology(release: string): Promise<IndicatorTopology | undefined>;
  getRelatedIndicators(
    ref: MeasureRef,
  ): Promise<
    { groups: TopologyGroup[]; relations: IndicatorRelation[] } | undefined
  >;
  searchMeasures(query: MeasureQuery): Promise<Measure[]>;
  getMeasure(ref: MeasureRef): Promise<Measure | undefined>;
  getCapabilities(ref: MeasureRef): Promise<SelectionCapabilities>;
  resolveInvestigation(
    recipe: InvestigationRecipe,
  ): Promise<InvestigationResult>;
  getSource(release: string, id: string): Promise<Source | undefined>;
}
