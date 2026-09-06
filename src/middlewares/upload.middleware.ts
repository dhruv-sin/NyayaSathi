import multer from "multer";
import fs from "node:fs"
const storage=multer.diskStorage({
    destination:function(req,file,cb){
        const dir = './public/temp';
        if(!fs.existsSync(dir)){
            fs.mkdirSync(dir,{ recursive: true })
        }
        cb(null,dir)
    },
    filename:function(req,file,cb){
        cb(null, Date.now() + '-' + file.originalname);
    }
})

export const upload = multer({ storage: storage,limits:{
    fileSize:100*1024*1024
} });