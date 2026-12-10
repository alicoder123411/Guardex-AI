import { Router } from 'express';
import { getSessions, getSession } from '../controllers/session.controller.js';
import { validateUuidParam } from '../middleware/validation.middleware.js';

const router = Router();

router.get('/', getSessions);
router.get('/:id', validateUuidParam('id'), getSession);

export default router;
