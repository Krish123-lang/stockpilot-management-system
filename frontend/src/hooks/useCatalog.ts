import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";

import { catalogService } from "../services/catalog";
import { getOrganizations, login, type LoginPayload } from "../services/auth";
import { setActiveOrganization } from "../lib/apiClient";

export function useProducts(search: string) {
  return useQuery({
    queryKey: ["products", search],
    queryFn: () => catalogService.products(search),
  });
}

export function useCategories() {
  return useQuery({ queryKey: ["categories"], queryFn: catalogService.categories });
}

export function useWarehouses() {
  return useQuery({ queryKey: ["warehouses"], queryFn: catalogService.warehouses });
}

export function useCreateProduct() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: catalogService.createProduct,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["products"] }),
  });
}

export function useCreateWarehouse() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: catalogService.createWarehouse,
    onSuccess: () => queryClient.invalidateQueries({ queryKey: ["warehouses"] }),
  });
}

export function useLogin() {
  return useMutation({
    mutationFn: (payload: LoginPayload) => login(payload),
    onSuccess: async () => {
      const organizations = await getOrganizations();
      if (organizations.length > 0) {
        setActiveOrganization(organizations[0].id);
      }
    },
  });
}

export function useOrganizations() {
  return useQuery({ queryKey: ["organizations"], queryFn: getOrganizations });
}
