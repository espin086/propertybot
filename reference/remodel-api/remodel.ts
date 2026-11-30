import { RelationMappings, Model } from 'objection';
import { NotFoundError } from 'util/errors';
import { Base } from './Base';
import { Material } from './Materials';
import { RemodelScalar } from './RemodelScalar';

export class Remodel extends Base {
    static tableName = 'remodels';
    static hasDeletedAt = false;

    id: string;
    name: string;
    complexity: string;
    room: string;
    zip: string;
    materialQuality: string;
    materialIdentifer: string;
    createdAt: string;
    updatedAt: string;
    materials: Material[];
    enrichedMaterials: any[];
    remodel_scalar: RemodelScalar;

    static get relationMappings(): RelationMappings {
        return {
            materials: {
                relation: Model.HasManyRelation,
                modelClass: Material,
                join: {
                    from: 'remodels.id',
                    to: 'materials.remodel_id',
                },
            },
            remodel_scalar: {
                relation: Model.HasManyRelation,
                modelClass: RemodelScalar,
                join: {
                    from: 'remodels.id',
                    to: 'remodel_scalars.remodel_id',
                },
            },
        };
    }

    static createNotFoundError(): NotFoundError {
        return new NotFoundError('Remodel not found');
    }
}
