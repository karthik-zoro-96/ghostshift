import {execFile} from 'node:child_process'
import {promisify} from 'node:util'
import {mkdir,rmdir} from 'node:fs/promises'
import {fileURLToPath} from 'node:url'
const cwd=fileURLToPath(new URL('.',import.meta.url))
async function run(status=false,print=()=>{},opts={}){
 const step=async name=>(await promisify(execFile)('python3',['shift.py',name],{cwd,timeout:180000,env:{...process.env,GHOST_GITHUB:opts.github?"1":""}})).stdout.trim()
 if(status)return step('status')
 const lock=cwd+'.running'
 await mkdir(lock)
 try{
  print(await step('start'))
  for(let i=0;i<3;i++)print(await step('next'))
  print(await step('finish'))
  if(opts.publish)print(await step('publish'))
  return await step('status')
 }finally{await rmdir(lock)}
}
export default {id:'ghostshift',name:'GhostShift',register(api){
 api.registerCli(({program})=>program.command('ghostshift').description('Run the checkout repair demo').option('--status','Show last report').option('--github','Generate fixes from labeled checkout issues').option('--publish','Open draft PRs after GitHub mode passes').action(async opts=>{if(opts.publish&&!opts.github)throw Error('Use --github with --publish');console.log(await run(opts.status===true,console.log,opts))}),{commands:['ghostshift'],descriptors:[{name:'ghostshift',description:'Repair checkout demo',hasSubcommands:false}]})
 api.registerCommand({name:'ghostshift',description:'Run checkout repair demo',requireAuth:true,handler:async()=>({text:await run()})})
}}
