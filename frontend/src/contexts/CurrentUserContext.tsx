import { createContext, ReactNode, useContext, useEffect, useState } from "react";

import { getCurrentUser } from "../api/users";
import type { UserPublic } from "../types/api";

interface CurrentUserContextValue {
  user: UserPublic | null;
  isLoading: boolean;
}

const CurrentUserContext = createContext<CurrentUserContextValue>({
  user: null,
  isLoading: true,
});

export function CurrentUserProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<UserPublic | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    getCurrentUser()
      .then(setUser)
      .catch(() => setUser(null))
      .finally(() => setIsLoading(false));
  }, []);

  return (
    <CurrentUserContext.Provider value={{ user, isLoading }}>
      {children}
    </CurrentUserContext.Provider>
  );
}

export function useCurrentUser() {
  return useContext(CurrentUserContext);
}
