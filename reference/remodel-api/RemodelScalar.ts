import { RelationMappings, Model } from 'objection';
import { NotFoundError } from 'util/errors';
import { Base } from './Base';
import { Material } from './Materials';

export class RemodelScalar extends Base {
    static tableName = 'remodel_scalars';
    static hasDeletedAt = false;

    id: string;
    remodelId: string;
    remodelName: string;
    scalarIdentifier: string;
    scalar: number;
    createdAt: string;
    updatedAt: string;

    static createNotFoundError(): NotFoundError {
        return new NotFoundError('Remodel scalar not found');
    }
}
