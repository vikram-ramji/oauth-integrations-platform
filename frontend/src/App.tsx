import "./App.css";
import IntegrationPage from "./components/IntegrationPage";
import { Toaster } from "./components/ui/sonner";

function App() {
  return (
    <div>
      <IntegrationPage />
      <Toaster richColors position="top-center" />
    </div>
  );
}

export default App;
