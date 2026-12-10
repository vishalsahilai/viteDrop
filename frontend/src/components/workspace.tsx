import LiveWorkspace from "./live-workspace";
export type WorkspacePage="dashboard"|"profile"|"search"|"new"|"requests"|"details"|"admin";
export function guardedWorkspace(page:WorkspacePage,path=''){
 return <LiveWorkspace page={page} id={page==='details'?decodeURIComponent(path.split('/').pop()||''):undefined}/>;
}
