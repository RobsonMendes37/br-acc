import { useEffect } from "react";
import { Navigate, Route, Routes } from "react-router";
import { RedirectIfAuth, RequireAuth } from "@/core/auth/AuthGuards";
import { useAuthStore } from "@/core/auth/useAuthStore";
import { syncAccessibilityToDom, useAuditorProfileStore } from "@/core/domain/useAuditorProfileStore";
import { AppShell } from "@/layouts/AppShell";
import { PublicShell } from "@/layouts/PublicShell";
import { AnalyticalMatrixPage } from "@/pages/AnalyticalMatrixPage";
import { AuditorProfilePage } from "@/pages/AuditorProfilePage";
import { AuditorRegisterPage } from "@/pages/AuditorRegisterPage";
import { AuditTrailDetailPage } from "@/pages/AuditTrailDetailPage";
import { AuditTrailsCatalogPage } from "@/pages/AuditTrailsCatalogPage";
import { CguReportsComparatorPage } from "@/pages/CguReportsComparatorPage";
import { CompanyDossier360Page } from "@/pages/CompanyDossier360Page";
import { DossierInteriorPage } from "@/pages/DossierInteriorPage";
import { ExecutiveDashboardPage } from "@/pages/ExecutiveDashboardPage";
import { GraphConluioExplorerPage } from "@/pages/GraphConluioExplorerPage";
import { InvestigationsKanbanPage } from "@/pages/InvestigationsKanbanPage";
import { PortalLoginPage } from "@/pages/PortalLoginPage";
import { PublicSharedDossierPage } from "@/pages/PublicSharedDossierPage";
import { SanctionedVendorsPage } from "@/pages/SanctionedVendorsPage";
import { StructuralPatternsPage } from "@/pages/StructuralPatternsPage";
import { UnifiedSearchPage } from "@/pages/UnifiedSearchPage";
import { WatchlistAlertsPage } from "@/pages/WatchlistAlertsPage";

export function App() {
  const restore = useAuthStore((s) => s.restore);
  const { fontScale, highContrast, reducedMotion, relaxedReading } = useAuditorProfileStore();

  useEffect(() => {
    restore();
  }, [restore]);

  useEffect(() => {
    syncAccessibilityToDom({ fontScale, highContrast, reducedMotion, relaxedReading });
  }, [fontScale, highContrast, reducedMotion, relaxedReading]);

  return (
    <Routes>
      <Route element={<PublicShell />}>
        <Route
          index
          element={
            <RedirectIfAuth>
              <PortalLoginPage />
            </RedirectIfAuth>
          }
        />
        <Route
          path="login"
          element={
            <RedirectIfAuth>
              <PortalLoginPage />
            </RedirectIfAuth>
          }
        />
        <Route
          path="register"
          element={
            <RedirectIfAuth>
              <AuditorRegisterPage />
            </RedirectIfAuth>
          }
        />
        <Route path="shared/:token" element={<PublicSharedDossierPage />} />
      </Route>

      <Route
        path="app"
        element={
          <RequireAuth>
            <AppShell />
          </RequireAuth>
        }
      >
        <Route index element={<ExecutiveDashboardPage />} />
        <Route path="search" element={<UnifiedSearchPage />} />
        <Route path="trilhas" element={<AuditTrailsCatalogPage />} />
        <Route path="trilhas/:trailId" element={<AuditTrailDetailPage />} />
        <Route path="tcc-anomalias" element={<Navigate to="/app/trilhas" replace />} />
        <Route path="fornecedores" element={<SanctionedVendorsPage />} />
        <Route path="sancionados" element={<SanctionedVendorsPage />} />
        <Route path="editais" element={<AnalyticalMatrixPage />} />
        <Route path="matriz" element={<AnalyticalMatrixPage />} />
        <Route path="empresa" element={<CompanyDossier360Page />} />
        <Route path="empresa/:entityId" element={<CompanyDossier360Page />} />
        <Route path="grafo" element={<GraphConluioExplorerPage />} />
        <Route path="grafo/:entityId" element={<GraphConluioExplorerPage />} />
        <Route path="analysis/:entityId" element={<GraphConluioExplorerPage />} />
        <Route path="cgu-comparador" element={<CguReportsComparatorPage />} />
        <Route path="padroes" element={<StructuralPatternsPage />} />
        <Route path="patterns" element={<StructuralPatternsPage />} />
        <Route path="baseline" element={<StructuralPatternsPage />} />
        <Route path="investigations" element={<InvestigationsKanbanPage />} />
        <Route path="investigations/:investigationId" element={<DossierInteriorPage />} />
        <Route path="alertas" element={<WatchlistAlertsPage />} />
        <Route path="configuracoes" element={<AuditorProfilePage />} />
        <Route path="perfil" element={<AuditorProfilePage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
