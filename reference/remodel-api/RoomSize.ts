import { NotFoundError } from 'util/errors';
import { Base } from './Base';

export class RoomSize extends Base {
    static tableName = 'room_sizes';
    static hasDeletedAt = false;

    id: string;
    room: string;
    roomArea: string;
    unit: string;
    slope: number;
    intercept: number;
    min: number;
    max: number;
    createdAt: string;
    updatedAt: string;

    static createNotFoundError(): NotFoundError {
        return new NotFoundError('Property not found');
    }
}
