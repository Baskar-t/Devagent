from impact_engine.components.change_collector import ChangeCollector
from impact_engine.components.affected_symbol_resolver import AffectedSymbolResolver
from impact_engine.components.route_impact_mapper import RouteImpactMapper
from impact_engine.components.test_selector import TestSelector
from impact_engine.components.impact_scorer import ImpactScorer

class ImpactEngine:
    def __init__(self):
        self.change_collector = ChangeCollector()
        self.symbol_resolver = AffectedSymbolResolver()
        self.route_mapper = RouteImpactMapper()
        self.test_selector = TestSelector()
        self.scorer = ImpactScorer()

    def analyze(self, repo_summary: dict, repo_symbols: list, graph_edges: list, files: list) -> dict:
        changed_files = self.change_collector.collect(files)
        affected_symbols = self.symbol_resolver.resolve(changed_files, repo_symbols)
        affected_routes = self.route_mapper.resolve(changed_files, graph_edges)
        tests_to_run = self.test_selector.select(repo_summary, changed_files, affected_routes)
        impact = self.scorer.score(changed_files, affected_symbols, affected_routes, tests_to_run)

        return {
            "changed_files": changed_files,
            "affected_symbols": affected_symbols,
            "affected_routes": affected_routes,
            "tests_to_run": tests_to_run,
            "impact_level": impact["impact_level"],
            "impact_score": impact["impact_score"],
            "impact_reasons": impact["impact_reasons"],
        }
