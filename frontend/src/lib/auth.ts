export const getToken = () =>
    typeof window === "undefined" ? null : localStorage.getItem("token");
  
  export const setToken = (t: string) => localStorage.setItem("token", t);
  export const clearToken = () => localStorage.removeItem("token");
  