import axios from 'axios';
import {create} from 'zustand';
export interface User {id:string;full_name:string;email:string;role:'DONOR'|'HOSPITAL'|'ADMIN';is_active:boolean}
export const useSession=create<{user:User|null;token:string|null;ready:boolean;set:(user:User|null,token:string|null)=>void}>((set)=>({user:null,token:null,ready:false,set:(user,token)=>set({user,token,ready:true})}));
export const api=axios.create({baseURL:process.env.NEXT_PUBLIC_API_URL||'http://localhost:8000/api/v1',withCredentials:true,timeout:120000});
api.interceptors.request.use(c=>{const t=useSession.getState().token;if(t)c.headers.Authorization=`Bearer ${t}`;return c});
let refreshing:Promise<void>|null=null;
export async function restore(){if(!refreshing)refreshing=api.post('/auth/refresh').then(r=>{const d=r.data.data;useSession.getState().set(d.user,d.access_token)}).catch(()=>useSession.getState().set(null,null)).finally(()=>{refreshing=null});await refreshing;}
api.interceptors.response.use(r=>r,async e=>{const c=e.config;if(e.response?.status===401&&c&&!c._retry&&!c.url.startsWith('/auth/')){c._retry=true;await restore();if(useSession.getState().token)return api(c)}return Promise.reject(e)});
export async function get<T>(path:string,params?:object):Promise<T>{return (await api.get(path,{params})).data.data}
export const home=(u:User)=>u.role==='DONOR'?'/donor/dashboard':u.role==='ADMIN'?'/admin/dashboard':'/requests';
export function errorMessage(e:unknown){if(axios.isAxiosError(e)){return e.response?.data?.error?.details?.map((d:{location:string[];message:string})=>`${d.location.slice(1).join('.')}: ${d.message}`).join('; ')||e.response?.data?.message||'Connection failed. Please retry.'}return e instanceof Error?e.message:'Operation failed'}
