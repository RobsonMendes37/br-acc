import { Component, type ErrorInfo, type ReactNode } from "react";
import { AlertTriangle, RefreshCw } from "lucide-react";

interface Props {
  children: ReactNode;
}

interface State {
  hasError: boolean;
}

export class ErrorBoundary extends Component<Props, State> {
  state: State = { hasError: false };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  componentDidCatch(error: Error, info: ErrorInfo) {
    console.error("BR-ACC Audit ErrorBoundary:", error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="h-dvh w-screen flex items-center justify-center bg-slate-50 p-6">
          <div className="max-w-md w-full rounded-xl border border-slate-300 bg-white p-6 text-center space-y-3 shadow-sm">
            <AlertTriangle size={24} className="mx-auto text-red-600" />
            <h2 className="text-base font-extrabold text-slate-900">Erro inesperado na interface</h2>
            <p className="text-xs text-slate-600">
              Recarregue a tela para restaurar a sessão de auditoria.
            </p>
            <button
              type="button"
              onClick={() => window.location.reload()}
              className="h-9 px-4 rounded-md bg-sky-600 text-white text-xs font-semibold inline-flex items-center gap-1.5 cursor-pointer"
            >
              <RefreshCw size={13} />
              <span>Recarregar</span>
            </button>
          </div>
        </div>
      );
    }
    return this.props.children;
  }
}
