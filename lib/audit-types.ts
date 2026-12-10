type Reading={note:string;claims:{event:string;quote:string;horizon:string;test:string;testable:boolean}[]};
export type Audit={
  conclusion:string;agreement:string;
  authors:{name:string;articles:number;without:number;new:number}[];
  cases:{status:string;label:string;person:string;title:string;quote:string;by:string;why:string;url:string;card?:string;sources?:string[]}[];
  articles:{id:string;person:string;date:string;title:string;url:string;registered:boolean;readings:Reading[]}[];
};
export type ArchiveCase={id:string;found:boolean;verdict:string;detail:string;sources:{url:string;note:string}[]};
