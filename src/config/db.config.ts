import mongoose from "mongoose";


export const DBconnect=async():Promise<void>=>{
    try{
        const connectionInstance=await mongoose.connect(`${process.env.MONGODB_URI}/${process.env.DB_NAME}`)
         console.log(`CONNECTED TO HOST : ${connectionInstance?.connection?.host}`);
    }catch(err){
        console.log('UNABLE TO CONNECT TO DB ')
        console.log('ERROR',err)
    }
}
