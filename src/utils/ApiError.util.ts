export class ApiError extends Error {
  public success: boolean = false;

  constructor(
    public statusCode: number,
    message: string = 'Something went wrong',
    public errors: string[] = [],
    stack: string = ''
  ) {
    super(message);
    this.message = message;

    if (stack) {
      this.stack = stack;
    } else {
      Error.captureStackTrace(this, this.constructor);
    }
  }
}