import { Router, type IRouter } from "express";
import healthRouter from "./health";
import courseRouter from "./course";

const router: IRouter = Router();

router.use(healthRouter);
router.use(courseRouter);

export default router;
