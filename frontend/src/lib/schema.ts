import { z } from "zod";

export const integrationTypes = ["Hubspot", "Airtable", "Notion"] as const;

export const IntegrationFormSchema = z.object({
  user: z.string().min(1, {
    message: "User ID cannot be empty.",
  }),
  org: z.string().min(1, {
    message: "Organization ID cannot be empty.",
  }),
  integrationType: z.enum(integrationTypes, {
    message: "Please select a valid integration.",
  }),
});

export type TIntegrationFormSchema = z.infer<typeof IntegrationFormSchema>;
