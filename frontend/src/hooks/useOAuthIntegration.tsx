import type { TIntegrationFormSchema } from "@/lib/schema";
import { authorizeIntegration, getCredentials } from "@/services/api";
import { useState } from "react";

export const useOAuthIntegration = () => {
  const [error, setError] = useState<string | null>(null);
  const [credentials, setCredentials] = useState<object | null>(null);
  const initiateOAuthFlow = async (data: TIntegrationFormSchema) => {
    setError(null);

    const formData = new FormData();
    formData.append("user_id", data.user);
    formData.append("org_id", data.org);

    try {
      const response = await authorizeIntegration(
        data.integrationType,
        formData
      );
      if (!response.data) {
        throw new Error("Authorization URL not received from the server");
      }
      const authUrl = response.data;
      const newWindow = window.open(
        authUrl,
        `${data.integrationType} Authorization`,
        "width=600,height=700,scrollbars=yes,resizable=yes"
      );
      if (!newWindow) {
        throw new Error("Failed to open authorization window");
      }

      return new Promise<void>((resolve, reject) => {
        const checkWindowClosed = setInterval(() => {
          if (newWindow.closed) {
            clearInterval(checkWindowClosed);
            checkOAuthStatus(data)
              .then(() => resolve())
              .catch((err) => reject(err));
          }
        }, 1000);

        // Timeout to close the window if it remains open for too long
        setTimeout(() => {
          clearInterval(checkWindowClosed);
          if (!newWindow.closed) {
            newWindow.close();
          }
          reject(new Error("OAuth timed out after 5 minutes"));
        }, 300000);
      });
    } catch {
      setError("Failed to authorize integration, please try again!");
    }
  };

  const checkOAuthStatus = async (data: TIntegrationFormSchema) => {
    const formData = new FormData();
    formData.append("user_id", data.user);
    formData.append("org_id", data.org);
    const response = await getCredentials(data.integrationType, formData);
    if (!response.data) {
      throw new Error("OAuth verification failed");
    }
    const credentials = response.data;
    setCredentials(credentials);
    return credentials;
  };

  return {
    initiateOAuthFlow,
    credentials,
    error,
    setError,
    setCredentials,
  };
};
