import { integrationTypes, type TIntegrationFormSchema } from "@/lib/schema";
import {
  Form,
  FormControl,
  FormField,
  FormItem,
  FormLabel,
  FormMessage,
} from "./ui/form";
import { Input } from "./ui/input";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "./ui/select";
import { Button } from "./ui/button";
import { Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";
import type { UseFormReturn } from "react-hook-form";

interface IntegrationFormProps {
  form: UseFormReturn<TIntegrationFormSchema>;
  isLoading: boolean;
  isConnected: boolean;
  selectedIntegration: string | undefined;
  onSubmit: (data: TIntegrationFormSchema) => void;
  onLoadItems: () => void;
  onClearConsole: () => void;
  resetForm: () => void;
  error: string | null;
  credentials?: object | null;
}

export default function IntegrationForm({
  form,
  isLoading,
  isConnected,
  selectedIntegration,
  onSubmit,
  onLoadItems,
  onClearConsole,
  resetForm,
  error,
  credentials,
}: IntegrationFormProps) {
  return (
    <Form {...form}>
      <form
        className="flex flex-col gap-4"
        onSubmit={form.handleSubmit(onSubmit)}
      >
        <FormField
          control={form.control}
          name="user"
          render={({ field }) => (
            <FormItem>
              <FormLabel>User</FormLabel>
              <FormControl>
                <Input placeholder="Enter user" {...field} />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <FormField
          control={form.control}
          name="org"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Organization</FormLabel>
              <FormControl>
                <Input placeholder="Enter organization" {...field} />
              </FormControl>
              <FormMessage />
            </FormItem>
          )}
        />
        <FormField
          control={form.control}
          name="integrationType"
          render={({ field }) => (
            <FormItem>
              <FormLabel>Integration</FormLabel>
              <Select
                onValueChange={(value) => {
                  field.onChange(value);
                  resetForm();
                }}
              >
                <FormControl>
                  <SelectTrigger className="w-full">
                    <SelectValue placeholder="Select integration" />
                  </SelectTrigger>
                </FormControl>
                <SelectContent>
                  {integrationTypes.map((type) => (
                    <SelectItem key={type} value={type}>
                      {type}
                    </SelectItem>
                  ))}
                </SelectContent>
              </Select>
              <FormMessage />
            </FormItem>
          )}
        />
        {selectedIntegration && (
          <Button
            type="submit"
            className={cn("mt-4 p-6", isConnected && "bg-green-700")}
            disabled={isLoading || isConnected}
          >
            {isConnected ? (
              `Connected to ${selectedIntegration}`
            ) : isLoading ? (
              <div>
                <Loader2 className="animate-spin mr-2" />
              </div>
            ) : (
              `Connect to ${selectedIntegration}`
            )}
          </Button>
        )}
        {credentials && (
          <div className="flex flex-col gap-4">
            <Button
              type="button"
              onClick={onLoadItems}
              disabled={isLoading}
              className="mt-4 p-5"
            >
              {isLoading ? <Loader2 /> : `Load Data to console`}
            </Button>
            <Button type="button" onClick={onClearConsole} className="p-5">
              Clear Console
            </Button>
          </div>
        )}
        {error && (
          <p className="p-4 bg-red-50 border border-red-200 rounded text-red-700">
            {error}
          </p>
        )}
      </form>
    </Form>
  );
}
