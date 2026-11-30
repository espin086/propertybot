import { NotFoundError } from 'util/errors';
import { Base } from './Base';

export class Material extends Base {
    static tableName = 'materials';
    static hasDeletedAt = false;

    id: string;
    remodelId: string;
    description: string;
    costPerUnit: number;
    unitType: string;
    units: number;
    quantityScaling: string;
    quantity: number;
    totalCost: number;
    createdAt: string;
    updatedAt: string;

    static createNotFoundError(): NotFoundError {
        return new NotFoundError('Property not found');
    }
}
