export interface LongPacket {format:"LONG-REV-1";folded:string;patches:[number,string][];sha256?:string}
export declare function fold(text:string):string;
export declare function encode(text:string):LongPacket;
export declare function decode(packet:LongPacket):string;
export declare function pack(text:string):Promise<LongPacket & {sha256:string}>;
export declare function unpack(packet:LongPacket):Promise<string>;
