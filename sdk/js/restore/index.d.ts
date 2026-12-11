export interface RestoreOptions { cautious?:boolean; signal?:AbortSignal }
export interface RestoreResult { restored:string; backend:"local-ngram"; rejected?:boolean; levels?:{high:number;medium:number;low:number}; review:string[]; unknown?:string[]; ambiguous?:string[]; elapsedMs?:number }
export declare class LongRestorer { constructor(options?:{workerURL?:URL|string}); restore(text:string,options?:RestoreOptions):Promise<RestoreResult>; close():void }
