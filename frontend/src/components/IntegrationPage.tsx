import { useState } from "react";
import IntegrationForm from "./IntegrationForm";
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "./ui/card";
import { useOAuthIntegration } from "@/hooks/useOAuthIntegration";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import {
  IntegrationFormSchema,
  type TIntegrationFormSchema,
} from "@/lib/schema";
import { loadData } from "@/services/api";
import { toast } from "sonner";

export default function IntegrationPage() {
  const [isLoading, setIsLoading] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const { initiateOAuthFlow, credentials, error, setError, setCredentials } =
    useOAuthIntegration();
  const form = useForm<TIntegrationFormSchema>({
    resolver: zodResolver(IntegrationFormSchema),
    defaultValues: {
      user: "Test User",
      org: "Test Org",
      integrationType: undefined,
    },
  });
  const selectedIntegration = form.watch("integrationType");

  const connectToIntegration = async (data: TIntegrationFormSchema) => {
    setIsLoading(true);
    try {
      await initiateOAuthFlow(data);
      toast.success(`Successfully connected to ${data.integrationType}`);
      setIsConnected(true);
    } catch {
      toast.error("Failed to connect to integration, please try again!");
    } finally {
      setIsLoading(false);
    }
  };

  const handleLoad = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const formData = new FormData();
      formData.append("credentials", JSON.stringify(credentials));
      const response = await loadData(selectedIntegration, formData);
      const data = response.data;
      if (!data) {
        throw new Error("No data received from the server");
      }
      console.log(data);
      toast.success("Data loaded successfully");
    } catch {
      setError("Failed to load data, please try again!");
      toast.error("Failed to load data, please try again!");
    } finally {
      setIsLoading(false);
    }
  };

  const clearConsole = () => {
    setError(null);
    console.clear();
    toast.success("Console cleared");
  };

  const resetForm = () => {
    setIsConnected(false);
    setCredentials(null);
    setError(null);
  };

  return (
    <div className="flex items-center justify-center h-screen">
      <Card className="w-full max-w-lg">
        <CardHeader>
          <CardTitle className="text-3xl text-center font-semibold">
            Connect an Integration
          </CardTitle>
          <CardDescription className="text-center text-lg text-muted-foreground">
            Select an integration to begin the authorization process.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <IntegrationForm
            form={form}
            isLoading={isLoading}
            isConnected={isConnected}
            selectedIntegration={selectedIntegration}
            onSubmit={connectToIntegration}
            onLoadItems={handleLoad}
            onClearConsole={clearConsole}
            error={error}
            credentials={credentials}
            resetForm={resetForm}
          />
        </CardContent>
      </Card>
    </div>
  );
}
