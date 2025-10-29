import { useSelector } from "react-redux";
import { RootState } from "@/store/store";

export const useAuth = () => {
  const isLoggedIn = useSelector((state: RootState) => state.auth.isLoggedIn);
  return { isLoggedIn };
};
